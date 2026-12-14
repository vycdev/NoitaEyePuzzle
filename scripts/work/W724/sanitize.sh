#!/bin/sh
# Targeted undefined-behavior checks after the four-reader overflow fix.
# The large timed extensions are not repeated.
set -eu
S=scripts/work/W724
G=generated/work_W724
export TMPDIR="$PWD/$G" CLANG_MODULE_CACHE_PATH="$PWD/$G/cache" PYTHONDONTWRITEBYTECODE=1
for program in test memorytest main replay; do
    clang++ -O2 -std=c++17 -Wno-return-type -fsanitize=undefined -fno-sanitize-recover=all \
       "$S/$program.cpp" -o "$G/checked_$program"
    case "$program" in
      test|memorytest) python3 -B "$S/control.py" | "$G/checked_$program" > "$G/checked_$program.log" ;;
      *) python3 -B "$S/run.py" "checked_$program" 60 ;;
    esac
    tail -1 "$G/checked_$program.log"
done
python3 -B - <<'PY'
from pathlib import Path
g=Path('generated/work_W724')
for name in ['test','memorytest','main','replay']:
    def normalized(filename):
        rows=[]
        with filename.open() as f:
            for line in f:
                a=line.split()
                if 'cpu' in a: a[a.index('cpu')+1]='CPU'
                elif name=='main': a[18]='CPU'
                rows.append(a)
        return rows
    assert normalized(g/(name+'.log'))==normalized(g/('checked_'+name+'.log'))
print('All four normalized outputs match.')
PY
