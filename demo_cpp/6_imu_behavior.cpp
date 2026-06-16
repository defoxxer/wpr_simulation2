#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/imu.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <tf2/LinearMath/Quaternion.h>
#include <tf2/LinearMath/Matrix3x3.h>
#include <cmath>

std::shared_ptr<rclcpp::Node> node;
rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr vel_pub;

const double target_yaw = 90.0;      // 目标航向角，单位：度
const double kp = 0.03;              // P：比例系数，误差越大，转向速度越大
const double ki = 0.0003;            // I：积分系数，用来消除长期存在的小偏差
const double kd = 0.002;             // D：微分系数，用来抑制误差变化过快造成的震荡
const double max_integral = 300.0;   // 积分限幅，避免积分项无限累积
const double max_angular_z = 0.8;    // 角速度限幅，避免机器人转得过猛
const double min_angular_z = 0.08;   // 最小转向角速度，避免小误差时速度太低导致收敛很慢
const double yaw_tolerance = 1.0;    // 航向角容许误差，小于这个角度就认为已经对准目标
const double forward_speed = 0.1;    // 前进速度，单位：m/s

double integral_error = 0.0;         // 积分误差：把历史误差按时间累加起来
double previous_error = 0.0;         // 上一次误差，用于计算误差变化率
rclcpp::Time previous_time;          // 上一次回调时间，用于计算两帧 IMU 数据的时间间隔
bool has_previous_error = false;     // 第一帧数据没有“上一次误差”，需要特殊处理

double NormalizeAngle(double angle)
{
    while (angle > 180.0)
    {
        angle -= 360.0;
    }
    while (angle < -180.0)
    {
        angle += 360.0;
    }
    return angle;
}

double Clamp(double value, double min_value, double max_value)
{
    if (value < min_value)
    {
        return min_value;
    }
    if (value > max_value)
    {
        return max_value;
    }
    return value;
}

void IMUCallback(const sensor_msgs::msg::Imu::SharedPtr msg)
{
    tf2::Quaternion tf2_quaternion;
    tf2_quaternion.setX(msg->orientation.x);
    tf2_quaternion.setY(msg->orientation.y);
    tf2_quaternion.setZ(msg->orientation.z);
    tf2_quaternion.setW(msg->orientation.w);

    tf2::Matrix3x3 matrix(tf2_quaternion);

    double roll, pitch, yaw;
    matrix.getRPY(roll, pitch, yaw);
    roll = roll * 180 / M_PI;
    pitch = pitch * 180 / M_PI;
    yaw = yaw * 180 / M_PI;

    rclcpp::Time current_time = node->get_clock()->now();
    double error = NormalizeAngle(target_yaw - yaw);
    double dt = 0.0;
    double derivative_error = 0.0;

    if (has_previous_error)
    {
        dt = (current_time - previous_time).seconds();
        if (dt > 0.0)
        {
            integral_error += error * dt;
            integral_error = Clamp(integral_error, -max_integral, max_integral);
            derivative_error = (error - previous_error) / dt;
        }
    }

    double p_term = kp * error;
    double i_term = ki * integral_error;
    double d_term = kd * derivative_error;
    double angular_z = p_term + i_term + d_term;
    angular_z = Clamp(angular_z, -max_angular_z, max_angular_z);

    if (std::fabs(error) < yaw_tolerance)
    {
        angular_z = 0.0;
        integral_error = 0.0;
    }
    else if (std::fabs(angular_z) < min_angular_z)
    {
        angular_z = std::copysign(min_angular_z, angular_z);
    }

    previous_error = error;
    previous_time = current_time;
    has_previous_error = true;

    geometry_msgs::msg::Twist vel_msg;
    vel_msg.angular.z = angular_z;
    vel_msg.linear.x = forward_speed;
    vel_pub->publish(vel_msg);

    RCLCPP_INFO_THROTTLE(
        node->get_logger(),
        *node->get_clock(),
        500,
        "roll= %.0f pitch= %.0f yaw= %.0f target= %.0f error= %.2f P= %.3f I= %.3f D= %.3f angular_z= %.3f",
        roll,
        pitch,
        yaw,
        target_yaw,
        error,
        p_term,
        i_term,
        d_term,
        angular_z
    );
}

int main(int argc, char** argv)
{
    rclcpp::init(argc, argv);

    node = rclcpp::Node::make_shared("imu_behavior_node");

    auto sub = node->create_subscription<sensor_msgs::msg::Imu>("/imu/data", 10, IMUCallback);

    vel_pub = node->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);

    rclcpp::spin(node);

    rclcpp::shutdown();

    return 0;
}
