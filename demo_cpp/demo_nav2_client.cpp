// 引入数学函数头文件，下面会用 std::cos 和 std::sin 把 yaw 角转换成四元数
#include <cmath>

// 引入智能指针等标准库工具，rclcpp 内部大量使用 std::shared_ptr
#include <memory>

// 引入 ROS2 C++ 客户端库，用于创建节点、打印日志、spin 等
#include "rclcpp/rclcpp.hpp"

// 引入 ROS2 action 客户端库，用于向 Nav2 发送导航 action 目标
#include "rclcpp_action/rclcpp_action.hpp"

// 引入 Nav2 的 NavigateToPose action 定义，这个 action 用于“导航到一个目标位姿”
#include "nav2_msgs/action/navigate_to_pose.hpp"

// 给 nav2_msgs::action::NavigateToPose 起一个短别名，后面写代码更简洁
using NavigateToPose = nav2_msgs::action::NavigateToPose;

// 给 NavigateToPose action 的 GoalHandle 类型起别名，用来保存服务器返回的目标句柄
using GoalHandleNavigateToPose = rclcpp_action::ClientGoalHandle<NavigateToPose>;

// C++ 程序入口，argc/argv 用于接收 ROS2 命令行参数
int main(int argc, char **argv)
{
  // 初始化 ROS2 客户端库，必须在创建节点之前调用
  rclcpp::init(argc, argv);

  // 创建一个普通 ROS2 节点，节点名为 nav2_client_node
  auto node = rclcpp::Node::make_shared("nav2_client_node");

  // 创建 NavigateToPose action 客户端，连接的 action 名称是 navigate_to_pose
  auto navigation_client = rclcpp_action::create_client<NavigateToPose>(node, "navigate_to_pose");

  // 等待 Nav2 的 navigate_to_pose action server 出现，最多等待 10 秒
  if (!navigation_client->wait_for_action_server(std::chrono::seconds(10)))
  {
    // 如果 10 秒内没有等到 action server，说明 Nav2 可能还没启动或没有激活
    RCLCPP_ERROR(node->get_logger(), "Action server not available after waiting");

    // 关闭 ROS2，释放相关资源
    rclcpp::shutdown();

    // 返回非 0 表示程序异常结束
    return 1;
  }

  // 创建一个 NavigateToPose 的目标消息，用来填写目标点的位置和朝向
  auto goal_msg = NavigateToPose::Goal();

  // 给目标位姿加时间戳，通常使用当前节点时钟的当前时间
  goal_msg.pose.header.stamp = node->get_clock()->now();

  // 指定目标点所在坐标系为 map，表示这个目标点是地图坐标系下的位置
  goal_msg.pose.header.frame_id = "map";

  // 设置目标点 x 坐标，单位 m
  goal_msg.pose.pose.position.x = -3.0;

  // 设置目标点 y 坐标，单位 m
  goal_msg.pose.pose.position.y = 2.0;

  // 设置目标朝向 yaw 角，单位 rad；1.57 rad 大约等于 90 度
  double theta = 1.57;

  // 机器人只在平面内转向时，四元数只需要设置 z 和 w 分量
  goal_msg.pose.pose.orientation.w = std::cos(theta * 0.5);

  // yaw 转四元数公式：z = sin(yaw / 2)
  goal_msg.pose.pose.orientation.z = std::sin(theta * 0.5);

  // 创建发送目标时的选项，这里没有设置反馈回调/结果回调，所以使用默认选项
  auto send_goal_options = rclcpp_action::Client<NavigateToPose>::SendGoalOptions();

  // 异步发送导航目标；注意这个 future 只表示“目标是否被服务器接收”，不是“导航是否完成”
  auto goal_handle_future = navigation_client->async_send_goal(goal_msg, send_goal_options);

  // 阻塞等待目标发送结果，也就是等待 Nav2 返回 goal handle
  auto goal_response =
    rclcpp::spin_until_future_complete(node, goal_handle_future);

  // 如果等待过程中失败或被中断，说明没有成功拿到目标句柄
  if (goal_response != rclcpp::FutureReturnCode::SUCCESS)
  {
    // 打印错误日志，提示目标发送过程失败
    RCLCPP_ERROR(node->get_logger(), "Failed to send navigation goal");

    // 关闭 ROS2
    rclcpp::shutdown();

    // 返回非 0 表示程序异常结束
    return 1;
  }

  // 从 future 中取出目标句柄，目标句柄用于继续查询导航结果
  GoalHandleNavigateToPose::SharedPtr goal_handle = goal_handle_future.get();

  // 如果目标句柄为空，表示 Nav2 action server 拒绝了这个目标
  if (!goal_handle)
  {
    // 打印错误日志，提示目标被拒绝；常见原因是 Nav2 未激活或目标格式异常
    RCLCPP_ERROR(node->get_logger(), "Navigation goal was rejected by server");

    // 关闭 ROS2
    rclcpp::shutdown();

    // 返回非 0 表示程序异常结束
    return 1;
  }

  // 目标已被 Nav2 接收，此时机器人开始执行导航，但还没有到达目标
  RCLCPP_INFO(node->get_logger(), "Navigation goal accepted, waiting for result...");

  // 异步请求该目标的最终执行结果，也就是等待机器人成功、失败或取消
  auto result_future = navigation_client->async_get_result(goal_handle);

  // 阻塞等待导航 action 的最终结果
  auto result_response =
    rclcpp::spin_until_future_complete(node, result_future);

  // 如果等待结果失败，说明程序没有成功拿到 action result
  if (result_response != rclcpp::FutureReturnCode::SUCCESS)
  {
    // 打印错误日志
    RCLCPP_ERROR(node->get_logger(), "Failed to get navigation result");

    // 关闭 ROS2
    rclcpp::shutdown();

    // 返回非 0 表示程序异常结束
    return 1;
  }

  // 取出 Nav2 返回的最终结果包装对象，里面包含状态码和结果消息
  auto result = result_future.get();

  // 根据 action 最终状态码判断导航是否真的完成
  switch (result.code)
  {
    // SUCCEEDED 表示 Nav2 认为机器人已经成功到达目标
    case rclcpp_action::ResultCode::SUCCEEDED:
      RCLCPP_INFO(node->get_logger(), "Arrived at waypoint!");
      break;

    // ABORTED 表示 Nav2 执行失败，例如规划失败、控制失败或恢复行为后仍无法到达
    case rclcpp_action::ResultCode::ABORTED:
      RCLCPP_ERROR(node->get_logger(), "Navigation was aborted");
      break;

    // CANCELED 表示导航任务被取消，例如用户或其他节点取消了 action goal
    case rclcpp_action::ResultCode::CANCELED:
      RCLCPP_WARN(node->get_logger(), "Navigation was canceled");
      break;

    // 其他状态统一按未知结果处理
    default:
      RCLCPP_ERROR(node->get_logger(), "Unknown navigation result code");
      break;
  }

  // 关闭 ROS2 客户端库，释放节点和通信资源
  rclcpp::shutdown();

  // 返回 0 表示程序正常结束
  return 0;
}
