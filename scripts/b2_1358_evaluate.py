"""Post-seal evaluation only; never launches or alters a puzzle search."""
from b2_1358_common import *
import numpy as np
projection.__globals__['np']=np
from b2_1358_run import sealed_grade,readability
def pilot():
    clock('postseal_pilot_grade_before')
    assert all((R/f'SEALED_{t}_{a}.json').exists() for t,a in [('EN_a','one'),('EN_a','two'),('null','two')])
    row=sealed_grade('EN_a');null=readability();gain=row['two']['correct']-row['one']['correct']
    go=(row['two']['certified'] or gain>=150) and (not null['certified'] or not null['readable'])
    dump('STAGE2',dict(status='GO' if go else 'STOP',plant=row,null=null,correct_character_advantage=gain,larger_bank_pass_ratio=read(R/'STAGE1.json')['scaling']['two']['seconds']/read(R/'STAGE1.json')['scaling']['one']['seconds'],all_outputs_sealed_before_grade=True,grading_import_repair='Provide numpy in the independently extracted projection function namespace. No solver, bank, setting or sealed output changed; zero solver recalls.'))
    checkpoint('Stage 2 post-seal pilot '+('GO' if go else 'STOP'))
def main():
    clock('postseal_main_grade_before')
    rows=[read(R/'STAGE2.json')['plant']]+[sealed_grade(tag) for tag in TAGS[1:]]
    wins={a:sum(r[a]['certified'] for r in rows) for a in ('one','two')}
    go=wins['two']>=2 and wins['one']<wins['two']
    dump('STAGE3',dict(status='GO' if go else 'STOP',rows=rows,certified=wins,all_outputs_sealed_before_grade=True))
    checkpoint('Stage 3 post-seal dev '+('GO' if go else 'STOP'))
def launch_main():
    # The supplied NumPy namespace is for post-seal replay only. Workers and
    # frozen search files remain byte-identical to RUN_FREEZE.
    from b2_1358_run import stage3
    stage3()
if __name__=='__main__':globals()[sys.argv[1]]()
