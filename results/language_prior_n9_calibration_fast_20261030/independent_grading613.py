"""Independent sealed-row grading, exact selection and historical witness audit."""
from common import *
from fractions import Fraction as F
import itertools,math
from base547 import physical
from validate613 import verify_old
OLD=REPO/'results/language_prior_n9_calibration_20261030'

def canonical(xs):
    names={};out=[]
    for x in xs:
        if x not in names:names[x]=len(names)
        out.append(names[x])
    return out

def grade_raw(root,stem,reference=None):
    out=json.loads((root/f'generated/solver/{stem}.output.json').read_text());ans=json.loads((root/f'generated/evaluator/{stem}.answer.json').read_text());snap=json.loads((root/f'generated/solver/{stem}.A_snapshot.json').read_text())
    truth=canonical([x for b in ans['plaintext'] for x in b]);rows=out['rows'];tr=next(r for r in rows if r['plaintext']==truth)
    maximum=max(F(r['A_weight']) for r in rows);top=[r for r in rows if F(r['A_weight'])==maximum]
    distances=[min(sum(x!=perm[y] for x,y in zip(truth,r['plaintext'])) for perm in itertools.permutations(range(3))) for r in top]
    is_top=F(tr['A_weight'])==maximum;material=is_top and any(50*d>len(truth) for d in distances)
    reason='material_tie' if material else 'strict_A_miss' if not is_top else 'untied' if len(top)==1 else 'nonmaterial_tie'
    assert set(snap['arms'])=={'A'}
    metric=dict(reason=reason,width=len(top),distances=distances,truth_top=is_top)
    if reference is not None:
        finite=[r for r in rows if r.get('B2_log2') is not None];winner=sorted(finite,key=lambda r:(-r['B2_log2'],r['plaintext']))[0]
        win=winner['plaintext']==truth;margin=tr['B2_log2']-max(r['B2_log2'] for r in top if r is not tr)
        m=max(r['B2_log2'] for r in finite);normalizer=m+math.log2(math.fsum(2**(r['B2_log2']-m) for r in finite))
        b_logpost=tr['B2_log2']-normalizer;a_post=F(tr['A_weight'])/sum((F(r['A_weight']) for r in rows),F(0));gain=b_logpost-math.log2(float(a_post))
        assert win==reference['win'] and len(top)==reference['width']
        assert abs(margin-reference['margin_bits'])<1e-12 and abs(gain-reference['posterior_gain_bits'])<1e-10
        metric.update(win=win,margin_bits=margin,posterior_gain_bits=gain)
    return metric

def main():
    clock('independent_raw_grading_before')
    assert (ROOT/'STAGE2_SEAL.json').exists() and (ROOT/'STAGE3.json').exists()
    for name,pin in read('STAGE2_SEAL.json')['files'].items():assert digest(ROOT/name)==pin
    s=read('STAGE3.json');fresh={r['stem']:r for r in s['fresh']['rows']};records=[]
    for c in read('STAGE2_SELECTION.json')['candidates']:
        if not c['complete']:continue
        m=grade_raw(ROOT,c['stem'],fresh.get(c['stem']));assert m['reason']==c['reason'] and m['width']==c['tie']['width'] and m['distances']==c['tie']['distances']
        records.append(dict(stem=c['stem'],**m))
    old_records=[]
    for r in s['pooled']['rows'][:8]:
        for name in [f'generated/solver/{r["stem"]}.output.json',f'generated/solver/{r["stem"]}.A_snapshot.json',f'generated/evaluator/{r["stem"]}.answer.json']:verify_old(OLD/name)
        old_records.append(dict(stem=r['stem'],**grade_raw(OLD,r['stem'],r)))
    planted=0
    for r in read('EQUALITY.json')['rows']:
        if r['stem'].startswith('oracle'):continue
        inp=OLD/f'generated/solver/{r["stem"]}.input.json';ans=OLD/f'generated/evaluator/{r["stem"]}.answer.json'
        verify_old(inp);verify_old(ans);a=json.loads(ans.read_text());p=json.loads(inp.read_text());assert physical(a['key'],a['plaintext'])==p['ciphertext'];planted+=1
    save('INDEPENDENT_RAW_GRADING.json',dict(status='PASS',fresh_complete_packets=len(records),fresh_graded_ties=len(fresh),pooled_historical_ties=len(old_records),historical_control_planted_witnesses=planted,independent_lexical_global_MAP=True,exact_A_selection_and_material_distances=True,posterior_A_exact_rational_normalization=True,B2_normalization_math_fsum=True,rows=records,historical_rows=old_records,checkpoint=clock('independent_raw_grading_checkpoint')))
    print('Independent raw grading, material selection and historical witnesses PASS',flush=True)
if __name__=='__main__':main()
