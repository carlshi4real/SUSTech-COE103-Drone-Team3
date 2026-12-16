# 飞控端源码

手机通过低功耗蓝牙连接 CH9141。模块通过串口把数据交给 STM32，飞控验证消息后再决定是否接受控制请求。

## 文件说明

- [PhoneUART.c](PhoneUART.c)　通过串口中断和缓冲区收发数据，记录溢出和接收错误。
- [PhoneController.c](PhoneController.c)　处理手机认证、指令解析、遥测回传和超时。
- [ControlMux.c](ControlMux.c)　在手机与遥控器之间选择当前控制来源，检查切换条件。
- [SecureRadio.c](SecureRadio.c)　把原有遥控器接入双控制源逻辑。
- [LinkDisplay.c](LinkDisplay.c)　在 OLED 上显示控制来源与连接状态。

## 使用场景

手机显示 LIVE 但操控无响应时，先核对当前控制来源。集成时使用本目录的无线和显示适配文件，复用任务 01 的协议和 LinkStatus。原厂驱动和实机密钥配置需单独提供。

[返回任务目录](../README.md)
