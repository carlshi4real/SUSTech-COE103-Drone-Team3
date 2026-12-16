#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
t=$(mktemp -d)
trap 'rm -f "$t/test"; rmdir "$t"' EXIT
for name in link status boot; do
 cc -std=c99 -I. -Iprotocol-认证与加密 -Idisplay-状态与显示 -Itests-电脑测试/mocks tests-电脑测试/test_$name.c protocol-认证与加密/SecureLink.c vendor-第三方加密库/aes.c display-状态与显示/LinkStatus.c -o "$t/test"
 "$t/test"
done
