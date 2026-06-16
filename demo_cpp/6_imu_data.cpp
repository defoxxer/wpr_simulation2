#include <rclcpp/rclcpp.hpp>  // 引入 ROS2 C++ 客户端库，提供节点、日志、订阅者、spin 等核心功能
#include <sensor_msgs/msg/imu.hpp>  // 引入 IMU 消息类型，用于接收 /imu/data 话题中的姿态、角速度、加速度数据
#include <tf2/LinearMath/Quaternion.h>  // 引入 tf2 四元数类型，用于保存和处理 IMU 姿态
#include <tf2/LinearMath/Matrix3x3.h>  // 引入 tf2 三维矩阵类型，用于把四元数转换成 roll/pitch/yaw

std::shared_ptr<rclcpp::Node> node;  // 定义全局节点指针，方便在回调函数中使用节点日志功能

// 定义 IMU 回调函数，每收到一帧 /imu/data 消息就自动执行一次。
void IMUCallback(const sensor_msgs::msg::Imu::SharedPtr msg)
{
    tf2::Quaternion tf2_quaternion;  // 创建 tf2 四元数对象，用来保存 IMU 消息中的 orientation 姿态
    tf2_quaternion.setX(msg->orientation.x);  // 读取 IMU 姿态四元数的 x 分量
    tf2_quaternion.setY(msg->orientation.y);  // 读取 IMU 姿态四元数的 y 分量
    tf2_quaternion.setZ(msg->orientation.z);  // 读取 IMU 姿态四元数的 z 分量
    tf2_quaternion.setW(msg->orientation.w);  // 读取 IMU 姿态四元数的 w 分量

    tf2::Matrix3x3 matrix(tf2_quaternion);  // 用四元数构造旋转矩阵，后面通过矩阵计算欧拉角

    double roll, pitch, yaw;  // 定义三个欧拉角变量：roll 横滚角、pitch 俯仰角、yaw 航向角
    matrix.getRPY(roll, pitch, yaw);  // 从旋转矩阵中计算 roll/pitch/yaw，默认单位是弧度
    roll = roll * 180 / M_PI;  // 将 roll 从弧度转换为角度，便于在终端观察
    pitch = pitch * 180 / M_PI;  // 将 pitch 从弧度转换为角度
    yaw = yaw * 180 / M_PI;  // 将 yaw 从弧度转换为角度
    RCLCPP_INFO(node->get_logger(), "roll= %.0f pitch= %.0f yaw= %.0f", roll, pitch, yaw);
    // 使用 ROS2 日志打印三个姿态角，%.0f 表示不显示小数部分
}

int main(int argc, char** argv)  // C++ 程序入口函数，argc/argv 用于接收命令行参数
{
    rclcpp::init(argc, argv);  // 初始化 ROS2 客户端库，必须在创建节点、订阅者之前调用

    node = std::make_shared<rclcpp::Node>("imu_data_node");  // 创建名为 imu_data_node 的 ROS2 节点

    // 创建订阅者：订阅 /imu/data 话题，收到 Imu 消息后调用 IMUCallback。
    auto sub = node->create_subscription<sensor_msgs::msg::Imu>(
        "/imu/data",  // 指定订阅的话题名，仿真或真实 IMU 驱动通常会发布这个话题
        10,  // QoS 队列长度，表示最多缓存 10 条尚未处理的 IMU 消息
        IMUCallback  // 指定收到 /imu/data 消息后要执行的回调函数
    );

    rclcpp::spin(node);  // 让节点进入循环等待状态，持续接收 IMU 数据并触发回调函数

    rclcpp::shutdown();  // 程序退出前关闭 ROS2，释放相关资源

    return 0;  // 返回 0 表示程序正常结束
}
