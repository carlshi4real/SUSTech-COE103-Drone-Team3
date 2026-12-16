# 状态与显示

把最近一次有效通信的时间转换成屏幕状态，帮助操作者区分等待配对、会话建立和数据中断。

## 文件说明

- [LinkStatus.c](LinkStatus.c)　判断状态。ERROR 表示尚未就绪，WAIT 表示等待绑定，SESSION 表示已建立会话但未记录有效数据。
- [LinkDisplay.c](LinkDisplay.c)　将设备识别信息和通信状态输出到 OLED。
- [LinkStatus.h](LinkStatus.h)　定义时间记录和状态查询接口。
- [LinkDisplay.h](LinkDisplay.h)　声明显示接口。

## 使用场景

有效数据间隔小于 500 毫秒时显示 LIVE，达到 500 毫秒显示 STALE，达到 3 秒显示 LOST。LIVE 说明近期有有效通信，不能单独证明电机已解锁或手机已获得控制权。

[返回任务目录](../README.md)
