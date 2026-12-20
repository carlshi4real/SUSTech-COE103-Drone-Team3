# DriftAssist-v2.3 · 增加上升气流辅助

沿用 V2.2 水平控制。激光定点悬停时，若高度、速度与原油门纠偏相符，最多额外降低一格油门 120 ms。默认气压定高模式不启用。

486 组垂直配对模拟。62 组触发补偿，57 组上冲高度减小，9 组停风下降峰速增加。未覆盖真实地面变化和传感器振动。

**验证范围**　曾烧录并读回核对。编译、读回与离线模拟均不能证明适飞。实机曾有起飞翻扣记录，原因尚未确认。保持拆桨，核对传感器方向、人工接管、失联保护以及控制周期。

## 构建

使用 Python 3 和 Arm GNU Toolchain 13.2.Rel1。解压后在包根目录执行。先从设备所有者的私有备份恢复本机对应的 PairConfig.h 和 PhoneConfig.h 到 drone/Secure/。请勿将配置和构建产物提交到仓库。缺少配置时无法构建配对固件。

```sh
python3 build_gnu.py --toolchain /path/to/arm-gnu-toolchain --role drone --project-root . --output-root out
```

输出文件位于 out/drone/drone-secure.hex。构建脚本保留 Flash 末尾 2 KiB。仅提供飞控端，配对遥控器和手机应用沿用原项目版本。

## 离线测试

进入 tests 目录运行 `bash checks.sh`。测试无需配对配置。控制逻辑见 drone/User/DriftAssist.h，main.patch 记录相对正常控制版的接入位置。竖直分支见 drone/User/Updraft.h。
