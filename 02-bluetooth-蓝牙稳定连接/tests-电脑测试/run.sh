#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
t=$(mktemp -d)
trap 'rm -f "$t/test"; rmdir "$t"' EXIT
a=../01-pairing-遥控器加密绑定
cc -std=c99 -Ifirmware-飞控端源码 tests-电脑测试/test_mux.c firmware-飞控端源码/ControlMux.c -o "$t/test"
"$t/test"
cc -std=c99 -Ifirmware-飞控端源码 -Itests-电脑测试/uart_mocks tests-电脑测试/test_uart.c firmware-飞控端源码/PhoneUART.c -o "$t/test"
"$t/test"
cc -std=c99 -Ifirmware-飞控端源码 -Itests-电脑测试/uart_mocks -Itests-电脑测试/phone_mocks -I"$a" -I"$a/protocol-认证与加密" -I"$a/display-状态与显示" tests-电脑测试/test_controller.c firmware-飞控端源码/PhoneController.c firmware-飞控端源码/ControlMux.c "$a/display-状态与显示/LinkStatus.c" "$a/protocol-认证与加密/SecureLink.c" "$a/vendor-第三方加密库/aes.c" -o "$t/test"
"$t/test"
