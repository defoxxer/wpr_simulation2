#include <rclcpp/rclcpp.hpp>  // 引入 ROS2 C++ 客户端库，提供节点、日志、发布者、订阅者、spin 等核心功能
#include <sensor_msgs/msg/laser_scan.hpp>  // 引入 LaserScan 激光雷达消息类型，用于接收 /scan 话题中的距离数据
#include <geometry_msgs/msg/twist.hpp>  // 引入 Twist 速度消息类型，用于向 /cmd_vel 发布底盘运动指令

std::shared_ptr<rclcpp::Node> node;  // 定义全局节点指针，方便在回调函数中使用节点日志和其他 ROS2 功能
rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr vel_pub;  // 全局速度发布者，在雷达回调中发布 /cmd_vel
int nCount = 0;  // 转向保持计数器：遇到障碍后持续转一段时间，避免刚转一点又马上前进

// 定义激光雷达回调函数，每收到一帧 /scan 数据就自动执行一次。
void LidarCallback(const sensor_msgs::msg::LaserScan::SharedPtr msg)
{
    int nNum = msg->ranges.size();  // 获取 ranges 数组长度，也就是这一帧激光雷达扫描包含多少个距离点

    int nMid = nNum / 2;  // 计算中间点下标，通常可以近似理解为机器人正前方方向
    float fMidDist = msg->ranges[nMid];  // 读取中间点距离，单位是米，用来判断机器人前方是否有障碍物
    RCLCPP_INFO(node->get_logger(), "ranges[%d] = %f m", nMid, fMidDist);  // 打印前方距离

    if (nCount > 0)  // 如果计数器大于 0，说明机器人还处在“持续转向避障”的阶段
    {
        nCount--;  // 每收到一帧雷达数据就把计数器减 1，逐步结束持续转向阶段
        return;  // 直接返回，不重新计算新的速度指令，让之前发布的转向速度继续生效
    }

    geometry_msgs::msg::Twist vel_msg;  // 创建速度消息对象，默认各个速度分量为 0
    if (fMidDist < 1.5f)  // 前方距离小于 1.5 米，认为有障碍物，需要转向避开
    {
        vel_msg.angular.z = 0.3;  // 设置绕 Z 轴角速度为 0.3 rad/s，机器人会向左转
        nCount = 100;  // 后续 100 帧雷达回调内保持这次转向效果
    }
    else  // 前方距离不小于 1.5 米，认为前方相对安全
    {
        vel_msg.linear.x = 0.6;  // 设置 X 方向线速度为 0.6 m/s，让机器人向前慢速移动
    }
    vel_pub->publish(vel_msg);  // 将速度消息发布到 /cmd_vel，仿真机器人底盘收到后执行运动
}

int main(int argc, char** argv)  // C++ 程序入口函数，argc/argv 用于接收命令行参数
{
    rclcpp::init(argc, argv);  // 初始化 ROS2 客户端库，必须在创建节点、发布者、订阅者之前调用

    node = std::make_shared<rclcpp::Node>("lidar_behavior_node");  // 创建名为 lidar_behavior_node 的 ROS2 节点

    // 创建速度发布者：向 /cmd_vel 发布 Twist 消息，控制机器人底盘运动。
    vel_pub = node->create_publisher<geometry_msgs::msg::Twist>(
        "/cmd_vel",  // 移动机器人底盘速度控制的常用标准话题
        10  // QoS 队列长度，表示最多缓存 10 条待发送速度消息
    );
    // 创建激光雷达订阅者：订阅 /scan 话题，收到 LaserScan 后调用 LidarCallback。
    auto lidar_sub = node->create_subscription<sensor_msgs::msg::LaserScan>(
        "/scan",  // 一般由仿真或真实激光雷达驱动发布
        10,  // QoS 队列长度，表示最多缓存 10 帧尚未处理的雷达消息
        LidarCallback  // 指定收到 /scan 数据后执行的回调函数
    );

    rclcpp::spin(node);  // 让节点进入事件循环，持续接收雷达数据并在回调中发布速度控制指令

    rclcpp::shutdown();  // 程序退出前关闭 ROS2，释放节点、发布者、订阅者等资源

    return 0;  // 返回 0 表示程序正常结束
}
