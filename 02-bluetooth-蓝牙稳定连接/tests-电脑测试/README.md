# 电脑测试

在电脑上用模拟输入检查程序逻辑，不连接无人机，也不会启动电机。测试配置仅供本目录使用。

## 文件说明

- [run.sh](run.sh)　调用 C 编译器逐组编译和执行，遇到失败即停止。
- [test_mux.c](test_mux.c)　检查控制权切换、超时和降落状态。
- [test_uart.c](test_uart.c)　检查串口缓冲、溢出和错误处理。
- [test_controller.c](test_controller.c)　模拟手机认证、遥测、篡改和断连。
- [phone_mocks/](phone_mocks/)　提供测试专用配置和简化的控制数据结构。
- [uart_mocks/](uart_mocks/)　模拟串口寄存器。

## 使用场景

在安装了 sh 和 cc 的电脑上，从仓库根目录执行以下命令。预期看到三行 PASS。结果只反映模拟环境，实际无线稳定性还需单独测试。

```sh
sh 02-bluetooth-蓝牙稳定连接/tests-电脑测试/run.sh
```

[返回任务目录](../README.md)
