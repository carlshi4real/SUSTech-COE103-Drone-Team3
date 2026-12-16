# 02 · 蓝牙稳定连接

本任务让手机与无人机建立稳定的数据连接，便于查看电量和姿态，并在断开后恢复通信。

手机端负责扫描和显示，CH9141 在蓝牙和串口之间转发数据，飞控端负责认证和控制权判断。排查故障时，可按这三个环节逐段检查。

## 文件导航

| 文件夹 | 用途 |
|---|---|
| [飞控端源码](firmware-飞控端源码/) | `PhoneUART` 收发串口数据，`PhoneController` 处理认证与遥测，`ControlMux` 决定手机或遥控器谁能下发指令。`SecureRadio` 和 `LinkDisplay` 是兼容手机的版本。 |
| [安卓客户端](android-安卓客户端/) | `MainActivity.java` 管理蓝牙连接和操作界面，`SecureCodec.java` 编解码，`VoiceInput.java` 处理语音。构建还需 Android SDK、Vosk、JNA 和语音模型。 |
| [苹果客户端](ios-苹果客户端/) | 用 Xcode 打开 DronePhone.xcodeproj。DronePhone.swift 负责界面和蓝牙，Protocol 存放通信协议。真机安装需签名。 |
| [调试记录](docs-调试记录/) | [串口排查](docs-调试记录/串口排查.md) 记录样机从 9600 调至 115200 bit/s 后的认证回传情况。 |
| [电脑测试](tests-电脑测试/) | `test_mux` 检查控制权切换，`test_uart` 模拟串口异常，`test_controller` 验证认证与遥测回传。 |

手机通过 BLE 连接 CH9141，模块通过串口与 STM32 通信。飞控复用[任务 01](../01-pairing-遥控器加密绑定/) 的协议和状态模块。两套 SecureRadio 和 LinkDisplay 只编译一套。实机配置单独保管。

## 电脑测试

从仓库根目录运行 `sh 02-bluetooth-蓝牙稳定连接/tests-电脑测试/run.sh`。三组测试通过，覆盖控制权切换、串口异常和认证回传。测试替身只供电脑使用，不能作为实机配置。

## 测试方法

连续观察 5 分钟，记录数据中断次数。断开并重连 5 次，分别计时到首次收到有效数据。

## 测试记录

| 日期 | 版本与条件 | 实测结果 | 资料链接 |
| --- | --- | --- | --- |
| 待填写 | | | |

[返回项目首页](../README.md)
