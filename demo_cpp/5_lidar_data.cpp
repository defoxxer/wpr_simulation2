#include <rclcpp/rclcpp.hpp>  // 引入 ROS2 C++ 客户端库，提供节点、日志、订阅者、spin 等核心功能
#include <sensor_msgs/msg/laser_scan.hpp>  // 引入激光雷达消息类型 LaserScan，用于接收 /scan 话题中的雷达数据

std::shared_ptr<rclcpp::Node> node;  // 定义一个全局节点指针，方便在回调函数中使用节点的日志功能

// 定义激光雷达回调函数，每收到一帧 /scan 数据就会自动调用一次。
void LidarCallback(const sensor_msgs::msg::LaserScan::SharedPtr msg)
{
    int nNum = msg->ranges.size();  // 获取 ranges 数组的长度，也就是这一帧激光扫描中距离点的数量

    int nMid = nNum / 2;  // 计算数组中间下标，通常可近似理解为机器人正前方方向的数据点
    float fMidDist = msg->ranges[nMid];  // 从 ranges 数组中取出中间点距离，单位是米
    RCLCPP_INFO(node->get_logger(), "ranges[%d] = %f m", nMid, fMidDist);  // 打印中间点编号和对应距离
}

int main(int argc, char** argv)  // C++ 程序入口函数，argc/argv 用于接收命令行参数
{
    rclcpp::init(argc, argv);  // 初始化 ROS2 客户端库，必须在创建节点、发布者、订阅者之前调用

    node = std::make_shared<rclcpp::Node>("lidar_data_node");  // 创建名为 lidar_data_node 的 ROS2 节点

    // 创建订阅者：订阅 /scan 话题，收到 LaserScan 消息后调用 LidarCallback。
    auto lidar_sub = node->create_subscription<sensor_msgs::msg::LaserScan>(
        "/scan",  // 指定订阅的话题名：/scan，一般用于发布二维激光雷达扫描数据
        10,  // QoS 队列长度，表示最多缓存 10 条尚未处理的消息
        LidarCallback  // 指定收到 /scan 消息后要执行的回调函数
    );

    rclcpp::spin(node);  // 让节点进入循环等待状态，持续接收话题消息并触发回调函数

    rclcpp::shutdown();  // 程序退出前关闭 ROS2，释放相关资源

    return 0;  // 返回 0 表示程序正常结束
}
