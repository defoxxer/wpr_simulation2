// 引入 ROS2 C++ 客户端库，提供节点、发布器、订阅器、日志、spin 等功能
#include <rclcpp/rclcpp.hpp>

// 引入 std_msgs/msg/String 消息类型，本例用字符串发送航点编号和接收导航结果
#include <std_msgs/msg/string.hpp>

// 引入 yaml-cpp，用来读取 ~/waypoints.yaml 中保存的航点名称
#include <yaml-cpp/yaml.h>

// 引入 getenv，用来读取 HOME 环境变量并拼出默认 waypoints.yaml 路径
#include <cstdlib>

// 引入 string，用来保存文件路径和航点名称
#include <string>

// 引入 vector，用来保存所有要依次前往的航点名称
#include <vector>

// 定义一个继承自 rclcpp::Node 的类，把航点导航发布/订阅逻辑封装成一个节点对象
class WaypointNavigationNode : public rclcpp::Node
{
public:
  // 构造函数会在创建节点对象时自动执行，用来初始化发布器、订阅器并加载航点文件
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

    // 声明 waypoints_file 参数，默认读取用户家目录下的 waypoints.yaml
    declare_parameter<std::string>("waypoints_file", GetDefaultWaypointFile());

    // 从参数服务器读取最终要使用的航点文件路径
    waypoint_file_ = get_parameter("waypoints_file").as_string();

    // 从 waypoints.yaml 中读取所有航点名称，并保存到 waypoint_names_ 队列中
    if (!LoadWaypointNames(waypoint_file_))
    {
      // 如果读取失败，就打印错误并返回；节点仍会存在，但不会发布导航任务
      RCLCPP_ERROR(get_logger(), "Failed to load waypoint file: %s", waypoint_file_.c_str());
      return;
    }

    // 打印成功读取到的航点数量
    RCLCPP_INFO(
      get_logger(),
      "Loaded %zu waypoints from %s",
      waypoint_names_.size(),
      waypoint_file_.c_str());

    // 等待 1 秒，给 /waterplus/navi_waypoint 的订阅者一点时间建立通信连接
    rclcpp::sleep_for(std::chrono::milliseconds(1000));

    // 发布第一个航点，开始顺序航点导航
    PublishCurrentWaypoint();
  }

private:
  // 获取默认航点文件路径，也就是 $HOME/waypoints.yaml
  std::string GetDefaultWaypointFile()
  {
    // getenv("HOME") 会返回当前用户家目录，例如 /home/aa
    const char* home = std::getenv("HOME");

    // 如果 HOME 环境变量不存在，就退回到当前目录下的 waypoints.yaml
    if (home == nullptr)
    {
      return "waypoints.yaml";
    }

    // 拼出默认航点文件完整路径
    return std::string(home) + "/waypoints.yaml";
  }

  // 从 waypoints.yaml 读取所有 Type 为 Waypoint 的航点名称
  bool LoadWaypointNames(const std::string& filename)
  {
    try
    {
      // 读取 YAML 文件内容
      YAML::Node yaml_node = YAML::LoadFile(filename);

      // 检查 Waypoints_Num 字段是否存在，这是文件中航点数量的入口
      if (!yaml_node["Waypoints_Num"])
      {
        RCLCPP_ERROR(get_logger(), "Waypoints_Num not found in %s", filename.c_str());
        return false;
      }

      // 读取航点数量
      const int num_waypoints = yaml_node["Waypoints_Num"].as<int>();

      // 清空旧航点列表，避免重复加载时残留旧数据
      waypoint_names_.clear();

      // 按 Waypoint_1、Waypoint_2、Waypoint_3 的顺序读取每个航点
      for (int i = 0; i < num_waypoints; ++i)
      {
        // 拼出当前航点在 YAML 中的键名
        const std::string waypoint_key = "Waypoint_" + std::to_string(i + 1);

        // 如果该航点节点不存在，就提示并跳过
        if (!yaml_node[waypoint_key])
        {
          RCLCPP_WARN(get_logger(), "%s not found in %s", waypoint_key.c_str(), filename.c_str());
          continue;
        }

        // 只读取 Type 为 Waypoint 的普通航点，预留以后区分充电桩等其他类型
        if (yaml_node[waypoint_key]["Type"].as<std::string>() != "Waypoint")
        {
          continue;
        }

        // 读取航点名称；这个名称会发给 wp_navi_server 查询对应坐标
        const std::string waypoint_name = yaml_node[waypoint_key]["Name"].as<std::string>();

        // 保存航点名称到顺序队列
        waypoint_names_.push_back(waypoint_name);

        // 打印读取到的航点，方便确认顺序是否符合预期
        RCLCPP_INFO(get_logger(), "Waypoint %d name: %s", i + 1, waypoint_name.c_str());
      }

      // 如果没有读到任何航点，就返回失败
      if (waypoint_names_.empty())
      {
        RCLCPP_ERROR(get_logger(), "No waypoint names loaded from %s", filename.c_str());
        return false;
      }

      // 读取成功
      return true;
    }
    catch (const YAML::Exception& e)
    {
      // 捕获 YAML 解析或文件读取异常，避免程序直接崩溃
      RCLCPP_ERROR(get_logger(), "YAML error while reading %s: %s", filename.c_str(), e.what());
      return false;
    }
  }

  // 发布当前索引指向的航点名称
  void PublishCurrentWaypoint()
  {
    // 如果当前索引已经越界，说明所有航点都已经处理完
    if (current_waypoint_index_ >= waypoint_names_.size())
    {
      RCLCPP_INFO(get_logger(), "All waypoints have been reached.");
      rclcpp::shutdown();
      return;
    }

    // 创建 String 消息对象，用来填写当前要前往的航点名称
    std_msgs::msg::String waypoint_msg;

    // 取出当前航点名称
    waypoint_msg.data = waypoint_names_[current_waypoint_index_];

    // 打印即将发布的航点序号和名称
    RCLCPP_INFO(
      get_logger(),
      "Go to waypoint %zu/%zu: %s",
      current_waypoint_index_ + 1,
      waypoint_names_.size(),
      waypoint_msg.data.c_str());

    // 发布航点名称，wp_navi_server 会收到该名称并调用 Nav2 去导航
    navigation_pub_->publish(waypoint_msg);
  }

  // 导航结果回调函数，每次 /waterplus/navi_result 收到消息时都会被调用
  void ResultCallback(const std_msgs::msg::String::SharedPtr msg)
  {
    // 判断收到的结果字符串是否为 "navi done"，表示导航任务已经完成
    if (msg->data == "navi done")
    {
      // 打印当前航点已经到达
      RCLCPP_INFO(
        get_logger(),
        "Arrived waypoint %zu/%zu: %s",
        current_waypoint_index_ + 1,
        waypoint_names_.size(),
        waypoint_names_[current_waypoint_index_].c_str());

      // 当前航点完成后，索引加 1，准备进入下一个航点
      ++current_waypoint_index_;

      // 继续发布下一个航点；如果已经没有下一个，函数内部会关闭节点
      PublishCurrentWaypoint();
      return;
    }

    // 如果收到失败、取消等结果，就停止顺序导航，避免继续执行后续航点
    RCLCPP_ERROR(get_logger(), "Navigation failed with result: %s", msg->data.c_str());
    rclcpp::shutdown();
  }

  // 航点请求发布器，用于向 /waterplus/navi_waypoint 发送航点编号
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr navigation_pub_;

  // 导航结果订阅器，用于监听 /waterplus/navi_result 的完成消息
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr result_sub_;

  // 当前使用的 waypoints.yaml 文件路径
  std::string waypoint_file_;

  // 从 waypoints.yaml 中读取到的航点名称队列
  std::vector<std::string> waypoint_names_;

  // 当前正在导航的航点索引，从 0 开始
  std::size_t current_waypoint_index_ = 0;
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
