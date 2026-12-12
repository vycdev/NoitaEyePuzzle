set -eu
# Avoid xcrun's shared lookup cache on command-line-tools installations.
clt=/Library/Developer/CommandLineTools
if [ -x "$clt/usr/bin/clang++" ] && [ -d "$clt/SDKs/MacOSX.sdk" ]; then
    export PATH="$clt/usr/bin:$PATH"
    export SDKROOT="$clt/SDKs/MacOSX.sdk"
fi
export TMPDIR="$PWD/generated/work_W472"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
clang++ -std=c++17 -O3 -dynamiclib scripts/work/W472/hub.cpp -o "$TMPDIR/fast.dylib"
clang++ -std=c++17 -O3 -dynamiclib scripts/work/W472/inventory.cpp -o "$TMPDIR/inventory.dylib"
clang++ -std=c++17 -O3 -dynamiclib scripts/work/W472/direct.cpp -o "$TMPDIR/direct.dylib"
clang++ -std=c++17 -O3 -dynamiclib scripts/work/W472/convolve.cpp -o "$TMPDIR/convolve.dylib"
clang++ -std=c++17 -O3 -dynamiclib scripts/work/W472/recheck.cpp -o "$TMPDIR/recheck.dylib"
clang++ -std=c++17 -O3 -dynamiclib scripts/work/W472/free.cpp -o "$TMPDIR/free.dylib"
