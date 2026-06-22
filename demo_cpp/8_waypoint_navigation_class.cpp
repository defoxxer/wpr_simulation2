// 引入 ROS2 C++ 客户端库，提供节点、发布器、订阅器、日志、spin 等功能
#include <rclcpp/rclcpp.hpp>

// 引入 std_msgs/msg/String 消息类型，本例用字符串发送航点编号和接收导航结果
#include <std_msgs/msg/string.hpp>

// 定义一个继承自 rclcpp::Node 的类，把航点导航发布/订阅逻辑封装成一个节点对象
class WaypointNavigationNode : public rclcpp::Node
{
public:
  // 构造函数会在创建节点对象时自动执行，用来初始化发布器、订阅器并发送第一个航点
  WaypointNavigationNode()
  // 调用父类 rclcpp::Node 的构造函数，并设置 ROS2 节点名为 waypoint_navigation_node
    : Node("waypoint_navigation_node")
  {
    // 创建一个 String 类型发布器，向 /waterplus/navi_waypoint 话题发布要前往的航点编号
    navigation_pub_ = create_publisher<std_msgs::msg::String>("/waterplus/navi_waypoint", 10);

    // 创建一个 String 类型订阅器，订阅 /waterplus/navi_result 话题接收导航结果
    result_sub_ = create_subscription<std_msgs::msg::String>(
      // 要订阅的话题名，通常由项目中负责航点导航的节点发布结果
      "/waterplus/navi_result",
      // QoS 队列深度，最多缓存 10 条还没来得及处理的消息
      10,
      // 绑定成员函数 ResultCallback 作为回调；this 表示当前对象，_1 表示收到的消息参数
      std::bind(&WaypointNavigationNode::ResultCallback, this, std::placeholders::_1));

    // 等待 1 秒，给订阅器/发布器和其他节点一点时间建立通信连接
    rclcpp::sleep_for(std::chrono::milliseconds(1000));

    // 创建一个 String 消息对象，用来填写要发送的航点编号
    std_msgs::msg::String waypoint_msg;

    // 设置消息内容为 "1"，表示请求导航到编号为 1 的航点
    waypoint_msg.data = "2";

    // 发布航点请求消息；其他节点收到后会开始执行对应航点导航
    navigation_pub_->publish(waypoint_msg);
  }

private:
  // 导航结果回调函数，每次 /waterplus/navi_result 收到消息时都会被调用
  void ResultCallback(const std_msgs::msg::String::SharedPtr msg)
  {
    // 判断收到的结果字符串是否为 "navi done"，表示导航任务已经完成
    if (msg->data == "navi done")
    {
      // 在终端打印到达提示
      RCLCPP_INFO(get_logger(), "Arrived !");
    }
  }

  // 航点请求发布器，用于向 /waterplus/navi_waypoint 发送航点编号
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr navigation_pub_;

  // 导航结果订阅器，用于监听 /waterplus/navi_result 的完成消息
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr result_sub_;
};

// C++ 程序入口，argc/argv 用于接收 ROS2 命令行参数
int main(int argc, char** argv)
{
  // 初始化 ROS2 客户端库，必须在创建任何 ROS2 节点前调用
  rclcpp::init(argc, argv);

  // 创建 WaypointNavigationNode 节点对象，并用 shared_ptr 管理生命周期
  auto node = std::make_shared<WaypointNavigationNode>();

  // 进入 ROS2 事件循环，持续处理订阅回调；没有这句就收不到导航结果消息
  rclcpp::spin(node);

  // 退出前关闭 ROS2，释放通信资源
  rclcpp::shutdown();

  // 返回 0 表示程序正常结束
  return 0;
}
