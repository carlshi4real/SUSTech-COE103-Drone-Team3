#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
t=$(mktemp -d)
trap 'rm -f "$t/test"; rmdir "$t"' EXIT
a=../01-pairing
cc -std=c99 -Ifirmware tests/test_mux.c firmware/ControlMux.c -o "$t/test"
"$t/test"
cc -std=c99 -Ifirmware -Itests/uart_mocks tests/test_uart.c firmware/PhoneUART.c -o "$t/test"
"$t/test"
cc -std=c99 -Ifirmware -Itests/uart_mocks -Itests/phone_mocks -I"$a" -I"$a/protocol" -I"$a/display" tests/test_controller.c firmware/PhoneController.c firmware/ControlMux.c "$a/display/LinkStatus.c" "$a/protocol/SecureLink.c" "$a/vendor/aes.c" -o "$t/test"
"$t/test"
