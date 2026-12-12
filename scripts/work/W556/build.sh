set -eu
mkdir -p generated/work_W556
export TMPDIR="$PWD/generated/work_W556"
export CLANG_MODULE_CACHE_PATH="$TMPDIR"
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -Wall -Wextra -O3 scripts/work/W556/subseq.cpp -o generated/work_W556/subseq
python3 -B scripts/work/W556/subseq.py
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -Wall -Wextra -O3 scripts/work/W556/bands.cpp -o generated/work_W556/bands
python3 -B scripts/work/W556/bands.py
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -Wall -Wextra -O3 scripts/work/W556/spacing.cpp -o generated/work_W556/spacing
python3 -B scripts/work/W556/spacing.py
python3 -B scripts/work/W556/stems.py
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -Wall -Wextra -O3 scripts/work/W556/skeleton.cpp -o generated/work_W556/skeleton
python3 -B scripts/work/W556/skeleton.py
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -std=c++17 -Wall -Wextra -O3 scripts/work/W556/panels.cpp -o generated/work_W556/panels
python3 -B scripts/work/W556/panels.py
python3 -B scripts/work/W556/copies.py
python3 -B scripts/work/W556/bands.py --width15
