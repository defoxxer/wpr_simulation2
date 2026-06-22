// 引入 ROS2 C++ 客户端库，提供节点、订阅器、spin 等功能
#include <rclcpp/rclcpp.hpp>

// 引入 ROS2 图像消息类型，摄像头图像通常通过 sensor_msgs/msg/Image 发布
#include <sensor_msgs/msg/image.hpp>

// 引入 cv_bridge，用于把 ROS2 图像消息转换成 OpenCV 的 cv::Mat
#include <cv_bridge/cv_bridge.h>

// 引入 OpenCV 图像处理模块，提供 cvtColor、inRange、morphologyEx 等函数
#include <opencv2/imgproc/imgproc.hpp>

// 引入 OpenCV GUI 模块，提供窗口显示和滑动条功能
#include <opencv2/highgui/highgui.hpp> 

// 定义一个全局 ROS2 节点指针，方便 main 和回调函数共享节点对象
std::shared_ptr<rclcpp::Node> node;

// 使用 OpenCV 命名空间，后面可以直接写 Mat、Scalar、Point 等类型
using namespace cv;

// 使用 C++ 标准库命名空间，后面可以直接写 vector 等类型
using namespace std;

// H 通道下限，H 表示 Hue 色相；OpenCV 中 H 的范围是 0 到 179
static int iLowH = 10;

// H 通道上限，这里 10 到 40 大致对应偏黄/橙色一类颜色，可通过滑动条实时调整
static int iHighH = 40;

// S 通道下限，S 表示 Saturation 饱和度；值越大颜色越鲜艳
static int iLowS = 90; 

// S 通道上限，255 表示允许最高饱和度
static int iHighS = 255;

// V 通道下限，V 表示 Value 明度；值越大图像越亮
static int iLowV = 1;

// V 通道上限，255 表示允许最高亮度
static int iHighV = 255;

// 摄像头图像订阅回调函数，每收到一帧 /kinect2/qhd/image_raw 图像就会执行一次
void CamRGBCallback(const sensor_msgs::msg::Image::SharedPtr msg)
{
    // 定义 cv_bridge 图像指针，用来保存转换后的 OpenCV 图像
    cv_bridge::CvImagePtr cv_ptr;

    // 将 ROS2 的 Image 消息转换成 OpenCV BGR8 图像
    // BGR8 是 OpenCV 常用格式，三个通道顺序是 Blue、Green、Red
    cv_ptr = cv_bridge::toCvCopy(msg, sensor_msgs::image_encodings::BGR8);

    // 从转换结果中取出 OpenCV 图像矩阵，后续所有图像处理都基于它进行
    Mat imgOriginal = cv_ptr->image;
    
    // 创建 HSV 图像变量，用来保存颜色空间转换后的结果
    Mat imgHSV;

    // 将 BGR 图像转换成 HSV 图像
    // HSV 更适合做颜色提取，因为 H 表示颜色类型，受光照强弱影响比 RGB 小一些
    cvtColor(imgOriginal, imgHSV, COLOR_BGR2HSV);

    // 创建 Mat 数组，用来分别保存 H、S、V 三个通道
    vector<Mat> hsvSplit;

    // 将三通道 HSV 图像拆分成 3 张单通道图像：hsvSplit[0]=H，hsvSplit[1]=S，hsvSplit[2]=V
    split(imgHSV, hsvSplit);

    // 对 V 明度通道做直方图均衡化，让亮度分布更均匀，减轻光照变化对阈值分割的影响
    equalizeHist(hsvSplit[2], hsvSplit[2]);

    // 将处理后的 H、S、V 三个通道重新合并成 HSV 图像
    merge(hsvSplit, imgHSV);

    // 创建二值化结果图像，白色区域表示满足 HSV 阈值的目标颜色区域
    Mat imgThresholded;

    // 根据当前滑动条设置的 H、S、V 上下限进行颜色阈值分割
    // 在范围内的像素会变成 255 白色，不在范围内的像素会变成 0 黑色
    inRange(imgHSV, 
        // HSV 下限
        Scalar(iLowH, iLowS, iLowV), 
        // HSV 上限
        Scalar(iHighH, iHighS, iHighV), 
        // 输出的二值图
        imgThresholded); 

    // 创建 5x5 的矩形形态学核，用于后续开运算和闭运算
    Mat element = getStructuringElement(MORPH_RECT, Size(5, 5));

    // 开运算：先腐蚀再膨胀，用来去掉小的白色噪点
    morphologyEx(imgThresholded, imgThresholded, MORPH_OPEN, element);

    // 闭运算：先膨胀再腐蚀，用来连接目标内部断开的白色区域
    morphologyEx(imgThresholded, imgThresholded, MORPH_CLOSE, element);

    // 目标中心点 x 坐标累加值，后面会除以像素数量得到平均 x
    int nTargetX = 0;

    // 目标中心点 y 坐标累加值，后面会除以像素数量得到平均 y
    int nTargetY = 0;

    // 统计二值图中目标颜色区域的白色像素数量
    int nPixCount = 0;

    // 获取二值图宽度，也就是图像列数
    int nImgWidth = imgThresholded.cols;

    // 获取二值图高度，也就是图像行数
    int nImgHeight = imgThresholded.rows;

    // 遍历二值图的每一行
    for (int y = 0; y < nImgHeight; y++)
    {
        // 遍历当前行的每一列
        for (int x = 0; x < nImgWidth; x++)
        {
            // 判断当前像素是否为 255，255 表示该像素属于阈值筛选出的目标区域
            if (imgThresholded.data[y * nImgWidth + x] == 255)
            {
                // 累加目标像素的 x 坐标
                nTargetX += x;

                // 累加目标像素的 y 坐标
                nTargetY += y;

                // 目标像素数量加 1
                nPixCount++;
            }
        }
    }

    // 如果白色像素数量大于 0，说明当前画面中检测到了目标颜色
    if (nPixCount > 0)
    {
        // 用所有目标像素的 x 坐标平均值估计目标中心 x 坐标
        nTargetX /= nPixCount;

        // 用所有目标像素的 y 坐标平均值估计目标中心 y 坐标
        nTargetY /= nPixCount;

        // 在终端打印目标中心像素坐标和目标区域像素数量
        printf("Target (%d, %d) PixelCount = %d\n", nTargetX, nTargetY, nPixCount);

        // 创建水平线起点，用于在原图上画十字标记
        Point line_begin = Point(nTargetX - 10, nTargetY);

        // 创建水平线终点
        Point line_end = Point(nTargetX + 10, nTargetY);

        // 在原图上画蓝色水平线，标出目标中心附近位置
        line(imgOriginal, line_begin, line_end, Scalar(255, 0, 0));

        // 设置竖直线起点
        line_begin.x = nTargetX; line_begin.y = nTargetY - 10; 

        // 设置竖直线终点
        line_end.x = nTargetX; line_end.y = nTargetY + 10; 

        // 在原图上画蓝色竖直线，和水平线组成十字标记
        line(imgOriginal, line_begin, line_end, Scalar(255, 0, 0));
    }
    else
    {
        // 如果没有任何白色像素，说明当前 HSV 阈值下没有检测到目标
        printf("Target disappeared...\n");
    }

    // 显示带有目标十字标记的原始 BGR 图像
    imshow("RGB", imgOriginal);

    // 显示 HSV 图像，便于观察颜色空间转换后的效果
    imshow("HSV", imgHSV);

    // 显示阈值分割后的二值图，白色区域就是检测到的目标区域
    imshow("Result", imgThresholded);

    // 让 OpenCV GUI 刷新窗口；参数 5 表示等待 5 毫秒
    cv::waitKey(5);
}

// C++ 程序入口，argc/argv 用于接收 ROS2 命令行参数
int main(int argc, char **argv)
{
    // 初始化 ROS2 客户端库，必须在创建节点前调用
    rclcpp::init(argc, argv);

    // 创建一个名为 cv_hsv_node 的节点
    node = std::make_shared<rclcpp::Node>("cv_hsv_node");

    // 创建图像订阅器，订阅 Kinect 彩色原始图像
    // 队列深度为 1，表示图像处理较慢时只保留最新一帧，避免画面延迟越来越大
    auto rgb_sub = node->create_subscription<sensor_msgs::msg::Image>(
        "/kinect2/qhd/image_raw", 1, CamRGBCallback);

    // 创建阈值调节窗口，后续 H/S/V 滑动条都会显示在这个窗口上
    namedWindow("Threshold", WINDOW_AUTOSIZE);

    // 创建 H 通道下限滑动条，OpenCV 中 Hue 取值范围是 0 到 179
    createTrackbar("LowH", "Threshold", &iLowH, 179);

    // 创建 H 通道上限滑动条
    createTrackbar("HighH", "Threshold", &iHighH, 179);

    // 创建 S 饱和度下限滑动条，S 取值范围是 0 到 255
    createTrackbar("LowS", "Threshold", &iLowS, 255);

    // 创建 S 饱和度上限滑动条
    createTrackbar("HighS", "Threshold", &iHighS, 255);

    // 创建 V 明度下限滑动条，V 取值范围是 0 到 255
    createTrackbar("LowV", "Threshold", &iLowV, 255);

    // 创建 V 明度上限滑动条
    createTrackbar("HighV", "Threshold", &iHighV, 255);

    // 创建原始图像显示窗口
    namedWindow("RGB"); 

    // 创建 HSV 图像显示窗口
    namedWindow("HSV"); 

    // 创建二值分割结果显示窗口
    namedWindow("Result"); 

    // 进入 ROS2 事件循环，持续接收图像并执行 CamRGBCallback
    rclcpp::spin(node);

    // 程序退出前关闭所有 OpenCV 窗口
    cv::destroyAllWindows();

    // 关闭 ROS2，释放通信资源
    rclcpp::shutdown();

    // 返回 0 表示程序正常结束
    return 0;
}
