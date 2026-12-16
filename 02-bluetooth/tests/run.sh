#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
t=$(mktemp -d)
trap 'rm -f "$t/test"; rmdir "$t"' EXIT
a=../01-pairing
cc -std=c99 -I. test_mux.c ControlMux.c -o "$t/test"
"$t/test"
cc -std=c99 -I. -Itests/uart_mocks tests/test_uart.c PhoneUART.c -o "$t/test"
"$t/test"
cc -std=c99 -I. -Itests/uart_mocks -Itests/phone_mocks -I"$a" tests/test_controller.c PhoneController.c ControlMux.c "$a/LinkStatus.c" "$a/SecureLink.c" "$a/vendor/aes.c" -o "$t/test"
"$t/test"
