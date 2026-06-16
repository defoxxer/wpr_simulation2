#include <rclcpp/rclcpp.hpp>  // ROS2 C++ 核心库，提供节点、日志、定时器等基础功能
#include <geometry_msgs/msg/twist.hpp>  // Twist 消息类型，包含线速度和角速度，用于控制机器人运动

int main(int argc, char** argv)
{
  rclcpp::init(argc, argv);  // 初始化 ROS2，必须在使用任何 ROS2 功能前调用
  auto node = std::make_shared<rclcpp::Node>("velocity_command_node");  // 创建节点，名称为 "velocity_command_node"

  // 创建发布者，话题名 "/cmd_vel"，队列长度 10
  // /cmd_vel 是 ROS 中控制机器人底盘运动的标准话题名，仿真器和真实机器人底盘驱动都监听这个话题
  auto vel_pub = node->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);

  geometry_msgs::msg::Twist vel_msg;  // 创建速度消息对象，用于填写要发送的速度值
  vel_msg.linear.x = 0.1;   // 前进速度：0.1 m/s（正值向前，负值向后）
  vel_msg.linear.y = 0.0;   // 左右平移速度：0.0（普通轮式机器人不支持横移）
  vel_msg.linear.z = 0.0;   // 垂直方向速度：0.0（地面机器人不使用此方向）
  vel_msg.angular.x = 0.0;  // 绕 X 轴旋转角速度：0.0（地面机器人不使用）
  vel_msg.angular.y = 0.0;  // 绕 Y 轴旋转角速度：0.0（地面机器人不使用）
  vel_msg.angular.z = 0.5;  // 绕 Z 轴旋转角速度：0.5（正值左转，负值右转，单位 rad/s）

  rclcpp::Rate loop_rate(30);  // 设置循环频率为 30Hz，即每秒发布 30 次速度指令
  while (rclcpp::ok())  // 循环条件：ROS2 正常运行时持续执行（Ctrl+C 后退出）
  {
    vel_pub->publish(vel_msg);  // 将速度消息发布到 /cmd_vel 话题，机器人收到后开始运动
    loop_rate.sleep();  // 按 30Hz 频率休眠，控制发布节奏，避免发布过快
  }

  rclcpp::shutdown();  // 释放 ROS2 资源，关闭节点

  return 0;
}
