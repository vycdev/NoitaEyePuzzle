#!/bin/sh
# From the repository root. Runs one native program at a time.
set -eu
S=scripts/work/W724
G=generated/work_W724
export PYTHONDONTWRITEBYTECODE=1
sh "$S/build.sh" rebuild test plants tolerance paneltest memorytest idleplants wideplants \
    main replay residual propagate slack elastic groups hitting exception split cutcheck \
    independent panel panelcheck memory memorycheck pair paircheck timing \
    compress idle idlecheck effective wide widemenu widecheck special upstream
python3 -B "$S/prepare.py"
sh "$S/controls.sh"
run_screen(){
    python3 -B "$S/run.py" "$1" "$2"
}
python3 -B "$S/example.py"
run_screen main 30
run_screen replay 30
run_screen residual 10
run_screen propagate 30
run_screen slack 30
run_screen elastic 30
run_screen groups 60
run_screen hitting 30
run_screen exception 90
run_screen split 20
run_screen cutcheck 20
python3 -B "$S/independent.py"
run_screen panel 355
run_screen panelcheck 375
run_screen memory 80
run_screen memorycheck 30
run_screen pair 175
run_screen paircheck 90
run_screen timing 367
run_screen compress 160
run_screen idle 315
run_screen idlecheck 100
run_screen effective 350
run_screen special 12
run_screen wide 402
run_screen widemenu 215
run_screen widecheck 320
python3 -B "$S/upstream.py"
python3 -B "$S/report.py"
