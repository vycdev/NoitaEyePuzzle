#!/bin/sh
# Regenerate only W741 receipts. This intentionally overwrites them.
set -eu
cd "$(dirname "$0")/../../.."
s=scripts/work/W741
export PYTHONDONTWRITEBYTECODE=1
sh "$s/build.sh" -DMEMO
python3 "$s/inputs.py"
python3 "$s/literal.py"
python3 "$s/check.py" guided
python3 "$s/check.py" memo
python3 "$s/check.py" decision
for name in controls preforce ahead pairs; do
    case "$name" in
        controls) flags=-DORIGINAL ;;
        preforce) flags='' ;;
        ahead) flags='-DMEMO -DAHEAD' ;;
        pairs) flags='-DMEMO -DAHEAD -DPAIRS' ;;
    esac
    W741_PRIMARY_ONLY=1 sh "$s/build.sh" $flags
    if [ "$name" = pairs ]; then
        python3 "$s/pairs.py"
        python3 "$s/conflict.py"
    else
        python3 "$s/check.py" "$name"
    fi
done
W741_PRIMARY_ONLY=1 sh "$s/build.sh" -DMEMO
python3 "$s/windows.py"
python3 "$s/landing.py" landing
python3 "$s/landing.py" protected
for file in switch width dense banks channel free single space; do
    python3 "$s/$file.py"
done
python3 "$s/space.py" timing
for file in stops hit perturb certify audit; do
    python3 "$s/$file.py"
done
