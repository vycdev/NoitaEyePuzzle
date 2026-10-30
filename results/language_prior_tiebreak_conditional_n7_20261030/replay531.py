"""Post-seal independent grouped-binomial arithmetic and copied-code audit."""
from common import *
import ast,math,collections
from fractions import Fraction as Q

def grouped_pmf(widths):
    # Different construction from the frozen per-case DP: each width group is
    # one exact Binomial(n,1/w) polynomial; multiply group polynomials.
    out=[Q(1)]
    for w,n in sorted(collections.Counter(widths).items()):
        poly=[Q(math.comb(n,k)*(w-1)**(n-k),w**n) for k in range(n+1)]
        product=[Q(0)]*(len(out)+n)
        for i,a in enumerate(out):
            for j,b in enumerate(poly):product[i+j]+=a*b
        out=product
    assert sum(out)==1
    return out

def function(path,name):
    module=ast.parse(path.read_text())
    return ast.dump(next(x for x in module.body if isinstance(x,ast.FunctionDef) and x.name==name),include_attributes=False)

def main():
    clock('independent_replay_before');s=read('STAGE1.json');checks={}
    for arm,sample in s['samples'].items():
        pmf=grouped_pmf([r['width'] for r in sample['rows']]);tail=sum(pmf[sample['wins']:])
        assert tail==Q(sample['exact_p_value']);checks[arm]=str(tail)
    pred=s['prediction'];pmf=grouped_pmf([r['width'] for r in s['samples']['POS']['rows']]);critical=next(k for k in range(41) if sum(pmf[k:])<Q(1,100));assert critical==pred['critical_wins']
    p=Q(pred['predicted_p_exact']);power=sum(Q(math.comb(40,k))*p**k*(1-p)**(40-k) for k in range(critical,41));assert power==Q(pred['power_exact'])
    origin=REPO/'results/language_prior_rung_c_n7_short_20261030';copies=[]
    for name in ['model518.py','source448.py','source_bounds.py','source_probability.py','language436.py']:
        assert digest(ROOT/name)==digest(origin/name);copies.append(name)
    for before,after in [('enumerate525.cpp','enumerate531.cpp'),('enumerate_n9_525.cpp','enumerate_n9_531.cpp')]:
        assert digest(origin/before)==digest(ROOT/after);copies.append(after)
    for name in ['alignment','tie_grade','make_synthetic','inputs_seal']:
        assert function(origin/'run525.py',name)==function(ROOT/'sampling531.py',name);copies.append(name)
    for name in ['coefficient','physical','params','generate','null_packet','select','grade','word_hit','grade_null']:
        assert function(origin/'base525.py',name)==function(ROOT/'base531.py',name);copies.append(name)
    # 531 lifts only Fraction's import to module scope; compare the arithmetic
    # AST after excluding this import-only statement from 525's function.
    legacy=next(x for x in ast.parse((origin/'finish525.py').read_text()).body if isinstance(x,ast.FunctionDef) and x.name=='poisson_tail')
    legacy.body=[x for x in legacy.body if not isinstance(x,ast.ImportFrom)]
    assert ast.dump(legacy,include_attributes=False)==function(ROOT/'finish531.py','poisson_tail');copies.append('poisson_tail (Fraction import lifted only)')
    # Re-scoring changes catalogue acquisition only, preserving both A and B2.
    expected=(origin/'base525.py').read_text();expected=expected[expected.index('def select('):expected.index('\ndef seal(')]
    expected=expected.replace('def select(stem,b2=False):','def rescore(stem,b2=True):').replace('cat=enumerate_packet(stem)',"cat=read(f'generated/solver/{stem}.catalogue.json')")
    assert function(ROOT/'scoring531.py','rescore')==ast.dump(ast.parse(expected).body[0],include_attributes=False)
    # Neither B2 ranking nor a B2 margin was available to the A-only screen.
    for candidate in read('POWER_POS_SELECTION.json')['candidates']:
        out=read(f"generated/solver/{candidate['stem']}.A_snapshot.json")
        assert set(out['arms'])=={'A'} and all('B2_log2' not in row for row in out['rows'])
    save('INDEPENDENT_REPLAY.json',dict(status='PASS',grouped_binomial_tails=checks,critical_wins=critical,exact_alternative_power=str(power),byte_or_AST_identical_copies=copies,scorer_changes_only_catalogue_acquisition=True,A_only_screen_verified=True,helper_correction='First post-seal AST comparison rejected the import-scope-only difference in poisson_tail. Replay comparison now excludes only the legacy local Fraction import. Frozen solver, power, outputs and protocol were unchanged.',checkpoint=clock('independent_replay_checkpoint')))
    print(json.dumps(read('INDEPENDENT_REPLAY.json')),flush=True)

if __name__=='__main__':main()
