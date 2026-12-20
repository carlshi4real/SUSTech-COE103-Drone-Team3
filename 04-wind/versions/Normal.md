# Normal · 正常控制版

保留遥控器、手机配对和原有定点控制，作为未增加漂移补偿的对照。

与 11 月 4 日 17:21 恢复版对应。可用于对照原始高度控制和水平速度环。

**验证范围**　曾烧录并读回核对。编译、读回与离线模拟均不能证明适飞。实机曾有起飞翻扣记录，原因尚未确认。保持拆桨，核对传感器方向、人工接管、失联保护以及控制周期。

## 构建

使用 Python 3 和 Arm GNU Toolchain 13.2.Rel1。解压后在包根目录执行。先从设备所有者的私有备份恢复本机对应的 PairConfig.h 和 PhoneConfig.h 到 drone/Secure/。请勿将配置和构建产物提交到仓库。缺少配置时无法构建配对固件。

```sh
python3 build_gnu.py --toolchain /path/to/arm-gnu-toolchain --role drone --project-root . --output-root out
```

输出文件位于 out/drone/drone-secure.hex。构建脚本保留 Flash 末尾 2 KiB。仅提供飞控端，配对遥控器和手机应用沿用原项目版本。
