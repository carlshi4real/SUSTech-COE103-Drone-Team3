# 04 · 抗风校准

减小侧风下的悬停偏移。

## 飞控版本下载

每个 ZIP 都有独立的 STM32 飞控源码、GNU 构建脚本和中文说明。抗风版另附测试和模拟数据。版本号按开发顺序排列，便于复现对照实验。实机配对配置和带密钥的烧录镜像仅在本地保存。

| 版本 | 变化 | 记录 |
| --- | --- | --- |
| [Normal](./versions/Normal.zip) · [说明](./versions/Normal.md) | 保留遥控器、手机配对和原有定点控制，作为未增加漂移补偿的对照。 | 曾烧录并读回核对 |
| [DriftAssist-v1](./versions/DriftAssist-v1.zip) · [说明](./versions/DriftAssist-v1.md) | 每轴最多增加 0.55°。光流与融合速度方向一致、原控制器已反向纠偏时才介入。 | 曾烧录并读回核对 |
| [DriftAssist-v2](./versions/DriftAssist-v2.zip) · [说明](./versions/DriftAssist-v2.md) | 每轴上限仍为 0.55°。连续三个采样检测到漂移加速后，辅助角每周期建立上限由 0.012° 提至 0.024°。 | 曾烧录并读回核对 |
| [DriftAssist-v2.1](./versions/DriftAssist-v2.1.zip) · [说明](./versions/DriftAssist-v2.1.md) | 单轴上限改为 0.75°，保留 V2 的快速响应门槛。 | 仅离线验证 |
| [DriftAssist-v2.2](./versions/DriftAssist-v2.2.zip) · [说明](./versions/DriftAssist-v2.2.md) | 常规上限 0.75°，仅在漂移持续加快且满足快速分支门槛时放宽至 0.90°。 | 曾烧录并读回核对 |
| [DriftAssist-v2.3](./versions/DriftAssist-v2.3.zip) · [说明](./versions/DriftAssist-v2.3.md) | 沿用 V2.2 水平控制。激光定点悬停时，若高度、速度与原油门纠偏相符，最多额外降低一格油门 120 ms。默认气压定高模式不启用。 | 曾烧录并读回核对 |

[下载校验清单](./versions/SHA256SUMS.txt) · 所有数据为简化模型计算，实测记录另列。

## 测试方法

固定风扇档位、距离和朝向，校准前后各测 5 次。用相同的悬停时长和测量方法比较平均偏移距离。

## 测试记录

| 日期 | 版本与条件 | 实测结果 | 资料链接 |
| --- | --- | --- | --- |
| 待填写 | | | |

[返回项目首页](../README.md)
