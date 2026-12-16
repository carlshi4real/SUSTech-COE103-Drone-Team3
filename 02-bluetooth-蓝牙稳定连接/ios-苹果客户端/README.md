# 苹果客户端

苹果端通过 CoreBluetooth 与无人机通信，使用 SwiftUI 显示操控界面和遥测信息。

## 文件说明

- [DronePhone.xcodeproj](DronePhone.xcodeproj)　用 Xcode 打开的项目文件，保存编译设置及源码引用。
- [DronePhone/DronePhone.swift](DronePhone/DronePhone.swift)　负责配置导入、设备选择、连接、操控界面和状态显示。
- [DronePhone/VoiceInput.swift](DronePhone/VoiceInput.swift)　处理麦克风输入与语音识别。
- [DronePhone/Protocol/](DronePhone/Protocol/)　供 Swift 调用的 C 通信协议和 AES 依赖。

## 使用场景

导入配置后先核对设备标识，再观察是否有持续的遥测更新。修改协议时检查此处的 C 副本是否与飞控一致。真机安装需要签名，私人配置不随工程发布。

[返回任务目录](../README.md)
