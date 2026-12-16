#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
t=$(mktemp -d)
trap 'rm -f "$t/test"; rmdir "$t"' EXIT
for name in link status boot; do
 cc -std=c99 -I. -Itests/mocks tests/test_$name.c SecureLink.c vendor/aes.c LinkStatus.c -o "$t/test"
 "$t/test"
done
