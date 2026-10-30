"""Closeout certification of the nominal B2 finite polynomial and expected gain."""
from common import *
from fractions import Fraction as F
import sys,math,statistics
sys.set_int_max_str_digits(0)
from formal_b2716 import FormalB2
from ideal716 import split,rational_bracket
from stats716 import compact_calibration

def run():
    clock('numerical_polynomial_before');save('NOMINAL_B2_FREEZE.json',dict(code={n:digest(ROOT/n) for n in ('formal_b2716.py','numerical716.py')},purpose='Certify the unchanged B2 source polynomial; not a new source model or calibration.',definition='Exact binary-rational exp2 table entries, exact22/25 and3/50 channel, exact decimal TC class masses, full latent/naming sum, conditional A-tie normalization. The existing Float64 evaluated posterior is compared separately.',checkpoint=clock('nominal_B2_frozen_before_its_scores')))
    rows=[];expected=[]
    for rec in read('AUTHENTICATION.json')['records']:
        stem=rec['stem'];root=REPO/rec['root'];p=json.loads((root/f'generated/solver/{stem}.input.json').read_text())['params'];out=json.loads((root/f'generated/solver/{stem}.output.json').read_text());exact=read(f'generated/exact/{stem}.json');model=json.loads((root/'generated/language_model.json').read_text());nominal=FormalB2(model);ws={}
        # Conditional ceiling requires only the eligible tie classes.
        for i in rec['eligible_indices']:
            r=out['rows'][i];ws[i]=F(r['class_mass'])*nominal.likelihood(p,split(r['plaintext'],p['lengths']))
        z=sum(ws.values(),F(0));post={i:w/z for i,w in ws.items()};sel=min(post,key=lambda i:(-post[i],out['rows'][i]['plaintext']));ip={int(i):F(q) for i,q in exact['posteriors'].items()};res=exact['result']
        assert sel==res['I_index']==res['B2_conditional_index']
        maxdiff=max(abs(post[i]-ip[i]) for i in post)
        maxeval=max(abs(post[i]-F.from_float(res['conditional_posteriors'][str(i)]['B2'])) for i in post)
        rows.append(dict(stem=stem,n=rec['n'],C=float(post[sel]),C_bracket=rational_bracket(post[sel]),selected=sel,win=sel==rec['truth_index'],max_B2_polynomial_vs_I_difference=float(maxdiff),max_B2_evaluation_difference=float(maxeval)))
        qvals=list(ip.values());gain=sum(float(q)*math.log2(float(q)*len(qvals)) for q in qvals);entropy=-sum(float(q)*math.log2(float(q)) for q in qvals)
        expected.append(dict(stem=stem,n=rec['n'],expected_conditional_gain_bits=gain,conditional_entropy_bits=entropy))
        save(f'generated/nominal_B2/{stem}.json',dict(posteriors={str(i):str(q) for i,q in post.items()}))
    summaries={}
    for n in (7,9):
        rr=[r for r in rows if r['n']==n];qs=[max(F(q) for q in read(f'generated/nominal_B2/{r["stem"]}.json')['posteriors'].values()) for r in rr];c=sum(qs,F(0))/len(qs)
        summaries[str(n)]=dict(C=float(c),C_bracket=rational_bracket(c),predicted_wins=float(sum(qs,F(0))),realised=sum(r['win'] for r in rr),calibration=compact_calibration(qs,sum(r['win'] for r in rr)),max_polynomial_vs_I_difference=max(r['max_B2_polynomial_vs_I_difference'] for r in rr),max_evaluation_difference=max(r['max_B2_evaluation_difference'] for r in rr),expected_gain_bits=statistics.mean(r['expected_conditional_gain_bits'] for r in expected if r['n']==n),mean_conditional_entropy_bits=statistics.mean(r['conditional_entropy_bits'] for r in expected if r['n']==n))
    save('NOMINAL_B2.json',dict(status='PASS',rows=rows,summaries=summaries,all100_selected_same=True,scope='The exact nominal B2 finite polynomial differs minutely from execution-threshold I, and the actual Float64 scorer differs minutely from this polynomial. Brackets here certify nominal-model C, not a statistical confidence interval.',checkpoint=clock('numerical_polynomial_checkpoint')))
    save('EXPECTED_INFORMATION_ROWS.json',dict(rows=expected))
    print(summaries,flush=True)
if __name__=='__main__':run()
