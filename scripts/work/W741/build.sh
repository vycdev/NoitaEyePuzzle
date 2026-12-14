#!/bin/sh
set -eu
cd "$(dirname "$0")/../../.."
mkdir -p generated/work_W741 results/work/W741
export TMPDIR="$PWD/generated/work_W741" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W741/clang"
for x in event words; do
    clang++ "$@" -Wall -Wextra -O3 -std=c++17 "scripts/work/W741/$x.cpp" -o "generated/work_W741/$x"
done
if [ "${W741_PRIMARY_ONLY:-0}" = 1 ]; then exit 0; fi
for x in windows landing switch width dense catalog channel free space hit cover robust certify verify_certificates; do
    clang++ "$@" -Wall -Wextra -O3 -std=c++17 "scripts/work/W741/$x.cpp" -o "generated/work_W741/$x"
done
clang++ "$@" -Wall -Wextra -O3 -std=c++17 -DINCLUDE_SPACE scripts/work/W741/landing.cpp -o generated/work_W741/protected
clang++ "$@" -Wall -Wextra -O3 -std=c++17 -DTIMING scripts/work/W741/space.cpp -o generated/work_W741/timing
