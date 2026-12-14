"""Recompile W714 with undefined-behavior checks and rerun finite controls."""
from verify import ROOT,TMP
from inputs import cells
import checks,cursor,spacing,rename,edits,two,third,splice,bounds,uneven
import os,subprocess


def checked(name):
    exe = TMP/('checked-'+name)
    env = dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'clang'))
    subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-Wpedantic','-O2',
                    '-fsanitize=undefined','-fno-sanitize-recover=all',
                    ROOT/'scripts/work/W714'/(name+'.cpp'),'-o',exe],env=env,check=True)
    return exe


def main():
    menu = list(cells())
    print('audit',subprocess.check_output([checked('audit')],cwd=TMP,text=True),flush=True)
    print('cursor',cursor.controls(checked('cursor'),cursor.bank(),menu),flush=True)
    exe = checked('spacing')
    print('spacing',spacing.check(exe),flush=True)
    print('rename',rename.checks(exe),flush=True)
    print('edits',edits.checks(checked('edits')),flush=True)
    print('two',two.controls(checked('two')),flush=True)
    print('third',third.controls(checked('third'),third.tables()),flush=True)
    print('splice',splice.controls(checked('splice')),flush=True)
    print('bounds',bounds.checks(checked('bounds')),flush=True)
    print('uneven',uneven.checks(checked('uneven')),flush=True)
    # Verify the remaining driver builds without starting another screen.
    for name in ('expanded','frontier','certify','local','cross'):
        checked(name)
    print('checks passed')


if __name__=='__main__':
    main()
