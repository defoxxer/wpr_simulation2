// 引入 ROS2 C++ 客户端库，提供节点创建、订阅器、spin 等基础功能
#include <rclcpp/rclcpp.hpp>

// 引入 ROS2 图像消息类型 sensor_msgs/msg/Image，摄像头图像通常以这个类型发布
#include <sensor_msgs/msg/image.hpp>

// 引入 cv_bridge，用于在 ROS2 图像消息和 OpenCV 图像 cv::Mat 之间转换
#include <cv_bridge/cv_bridge.h>

// 引入 OpenCV 图像处理模块，这里虽然没有复杂处理，但 cv_bridge/OpenCV 图像常会配合使用
#include <opencv2/imgproc/imgproc.hpp>

// 引入 OpenCV 高层 GUI 模块，用于 namedWindow、imshow、waitKey 等窗口显示函数
#include <opencv2/highgui/highgui.hpp>

// 定义一个全局 ROS2 节点指针，方便回调函数和 main 函数共享节点对象
std::shared_ptr<rclcpp::Node> node;

// 摄像头 RGB 图像订阅回调函数，每当 /kinect2/qhd/image_raw 收到一帧图像时都会调用
void CamRGBCallback(const sensor_msgs::msg::Image::SharedPtr msg)
{
    // 定义 cv_bridge 的图像指针，用来保存转换后的 OpenCV 图像
    cv_bridge::CvImagePtr cv_ptr;

    // 将 ROS2 的 sensor_msgs/msg/Image 转换为 OpenCV 可处理的 BGR8 格式图像
    // BGR8 是 OpenCV 默认常用的 8 位三通道彩色图像格式，通道顺序是 Blue、Green、Red
    cv_ptr = cv_bridge::toCvCopy(msg, sensor_msgs::image_encodings::BGR8);

    // 从 cv_bridge 转换结果中取出真正的 OpenCV 图像矩阵 cv::Mat
    cv::Mat imgOriginal = cv_ptr->image;

    // 在名为 RGB 的窗口中显示当前图像帧
    cv::imshow("RGB", imgOriginal);

    // 让 OpenCV GUI 有机会刷新窗口；参数 1 表示等待 1 毫秒
    // 如果没有 waitKey，imshow 创建的窗口通常不会正常刷新
    cv::waitKey(1);
}

// C++ 程序入口，argc/argv 用于接收 ROS2 命令行参数
int main(int argc, char **argv)
{
    // 初始化 ROS2 客户端库，必须在创建节点前调用
    rclcpp::init(argc, argv);

    // 创建一个名为 cv_image_node 的 ROS2 节点
    node = std::make_shared<rclcpp::Node>("cv_image_node");

    // 创建图像订阅器，订阅 Kinect 彩色图像话题
    // 话题类型是 sensor_msgs/msg/Image，队列深度为 1，表示只保留最新一帧，避免图像处理跟不上时堆积延迟
    auto rgb_sub = node->create_subscription<sensor_msgs::msg::Image>(
        // 摄像头原始图像话题；在本仿真中由 Kinect 插件发布
        "/kinect2/qhd/image_raw", 1, CamRGBCallback);

    // 创建一个名为 RGB 的 OpenCV 显示窗口
    cv::namedWindow("RGB");

    // 进入 ROS2 事件循环，持续接收图像消息并触发 CamRGBCallback 回调
    rclcpp::spin(node);
    
    // spin 结束后关闭所有 OpenCV 创建的窗口
    cv::destroyAllWindows();
    
    // 关闭 ROS2，释放节点和通信资源
    rclcpp::shutdown();

    // 返回 0 表示程序正常结束
    return 0;
}
