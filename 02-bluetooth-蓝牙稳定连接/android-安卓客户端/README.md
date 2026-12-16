# 安卓客户端

安卓端负责发现蓝牙设备、导入配对配置、发送操作请求和显示回传状态。这里保存源码及应用清单，未附带签名或安装包。

## 文件说明

- [AndroidManifest.xml](AndroidManifest.xml)　声明应用入口、蓝牙功能与权限。
- [src/com/carlshi/drone/MainActivity.java](src/com/carlshi/drone/MainActivity.java)　管理设备扫描、连接、界面交互和状态更新。
- [src/com/carlshi/drone/SecureCodec.java](src/com/carlshi/drone/SecureCodec.java)　对通信帧进行编码和验证。
- [src/com/carlshi/drone/VoiceInput.java](src/com/carlshi/drone/VoiceInput.java)　处理语音输入，供界面识别口令。

## 使用场景

设备搜索不到时，先查蓝牙权限和扫描逻辑。若已连接但认证超时，再检查配置与通信编码。构建需要 Android SDK、Vosk、JNA 及语音模型。

[返回任务目录](../README.md)
