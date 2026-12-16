# 01 · 遥控器识别与加密绑定

降落后保持绑定，拒绝其他遥控器接管。

## 文件导航

- [SecureLink.c](SecureLink.c) 实现握手、32 字节帧的 AES-CCM 认证加密和序号检查。密钥预先配置，不随控制帧发送。
- [SecureRadio.c](SecureRadio.c) 对接 nRF24L01。[BootCounter.c](BootCounter.c) 保存启动计数，[LinkStatus.c](LinkStatus.c) 和 [LinkDisplay.c](LinkDisplay.c) 负责状态判断和显示。
- [vendor](vendor/) 保留 tiny-AES-c 源码、来源及许可。移植需原工程的 STM32、无线和 OLED 驱动，实机 PairConfig.h 单独保管。

## 电脑测试

从仓库根目录运行 `sh 01-pairing/tests/run.sh`。三组测试通过，覆盖错误密钥、篡改、重放、降落后绑定、重启计数及状态切换。多机实测另记下表。

## 测试方法

降落后用原遥控器恢复控制 5 次，记录成功次数。用其他遥控器尝试接管 10 次，记录拒绝次数。

## 测试记录

| 日期 | 版本与条件 | 实测结果 | 资料链接 |
| --- | --- | --- | --- |
| 待填写 | | | |

[返回项目首页](../README.md)
