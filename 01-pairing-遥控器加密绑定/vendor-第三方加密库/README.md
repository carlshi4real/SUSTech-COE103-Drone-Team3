# 第三方加密库

这里保存项目依赖的 tiny-AES-c。它提供基础 AES 运算，供上层协议组合成 AES-CCM 认证加密。

## 文件说明

- [aes.c](aes.c)　实现 AES 分组运算。
- [aes.h](aes.h)　定义接口和编译选项。
- [SOURCE.json](SOURCE.json)　记录上游来源、项目改动和文件校验值。
- [unlicense.txt](unlicense.txt)　保存上游许可文本。

## 使用场景

更新第三方代码时，用来源记录核对版本，保留许可并重新运行协议测试。修改绑定流程或数据帧时，优先查看认证与加密目录的 SecureLink.c。

[返回任务目录](../README.md)
