"""Independent exhaustive replay; these checks do not regrade the frozen rule."""
from eb1352_common import *
import subprocess


def run():
    clock('audit_before')
    binary=G/'eb1352_audit'
    subprocess.run(['clang++','-std=c++17','-O2','scripts/eb1352_audit.cpp','-o',str(binary)],check=True,timeout=60)
    cells=json.loads((R/'CENSUS.json').read_text())['cells']
    result=[]
    for c in cells[:4]:
        clock('audit_cell_before',cell=c['cell'])
        inp=ROOT/c['input']['path'];out=G/(f"audit_cell{c['cell']:02d}.json")
        subprocess.run([str(binary),str(inp),str(out)],check=True,timeout=299)
        got=json.loads(out.read_text())
        expected=[[r[kind]['keys'] for r in c['rungs']] for kind in ('plant','null')]
        assert got['all_keys']==c['all_keys'] and got['counts']==expected
        result.append(dict(cell=c['cell'],all_keys=got['all_keys'],
            all_eight_counts_exact=True,seconds=got['seconds'],output=pin(out)))
    # Inspect only task-owned fixtures: terminal-only actions are unobserved,
    # even though the corresponding letter itself is present in the message.
    c=cells[4];p=json.loads((ROOT/c['fixture']['path']).read_text())
    text=p['language'][p['target']]
    used=sorted(set(sum(text,[])))
    followed=sorted(set(sum([row[:-1] for row in text],[])))
    unobserved=[x for x in (1,2) if x not in followed]
    assert len(unobserved)==1
    j=unobserved[0]
    assert accepted(p['n'],p['law'],p['bank'],j)==131
    assert all(r['plant']['keys']==131 and r['plant']['texts']==1 and
               r['plant']['read_path_signatures']==1 and r['null']['keys']==0
               for r in c['rungs'])
    stage0=json.loads((R/'STAGE0.json').read_text())
    stage1=json.loads((R/'STAGE1.json').read_text())
    assert stage0['status']=='PASS' and stage1['status']=='STOP'
    dump('AUDIT',dict(status='PASS',independent_full_key_censuses=result,
        independent_keys_enumerated=sum(v['all_keys'] for v in result),
        independent_count_comparisons=8*len(result),
        unobserved_row_witness=dict(cell=4,emitted_letters=used,
            followed_letters=followed,terminal_only_letter=j,
            legal_unused_rows=131,plaintext_count=1,null_solutions=0,
            conclusion='Raw full-key uniqueness is not necessary for unique plaintext plus an empty matched finite-language null; no owner-gate claim.'),
        stage0_exact=True,calibration_stop_preserved=True,
        stage2_run=False,eyes_fit=False,readable_text_recovered=False))
    clock('audit_complete',keys=sum(v['all_keys'] for v in result))


if __name__=='__main__':run()
