"""Deterministic tables rebuilt solely from saved716 rows/receipts."""
from common import *
from fractions import Fraction as F
from decimal import Decimal,localcontext
import sys,statistics,collections,argparse
sys.set_int_max_str_digits(0)

def decimal_fraction(s):
    q=F(s)
    with localcontext() as c:
        c.prec=42
        return str(Decimal(q.numerator)/Decimal(q.denominator))
def build():
    census=read('CENSUS_ROWS.json')['rows'];ceilings=read('CEILING.json')['summaries'];nominal=read('NOMINAL_B2.json')['summaries'];anatomy=read('ANATOMY.json');rivals=read('RIVAL_ROWS.json')['rows'];proj=read('PROJECTION.json');rows={}
    rows['ceilings']=[]
    for n in (9,7):
        rr=[r for r in census if r['n']==n];s=ceilings[str(n)];b=nominal[str(n)];qs=[]
        for r in rr:
            ps=read(f'generated/exact/{r["stem"]}.json')['posteriors'];qs.append(max(F(q) for q in ps.values()))
        assert abs(float(sum(qs,F(0))/len(qs))-s['I_C'])<1e-16
        rows['ceilings'].append(dict(N=n,ties=len(rr),I_C=s['I_C'],I_bracket_decimal=list(map(decimal_fraction,s['I_C_bracket'])),I_bracket_exact=s['I_C_bracket'],B2_nominal_C=b['C'],B2_nominal_bracket_decimal=list(map(decimal_fraction,b['C_bracket'])),realised=sum(r['I_win'] for r in rr),predicted=float(sum(qs,F(0))),PB_le=s['I_calibration']['lower']['value'],PB_ge=s['I_calibration']['upper']['value'],PB_two_sided=s['I_calibration']['two_sided']['value'],B2_PB_le=b['calibration']['lower']['value'],B2_PB_ge=b['calibration']['upper']['value'],B2_PB_two_sided=b['calibration']['two_sided']['value'],n_star=s['power']['lower']['n_star'],n_star_upper=s['power']['upper']['n_star'],hours=s['power']['lower']['hours'],disagreements=len(s['disagreement_ids']),sign_p=s['paired_sign_test']['p_two_sided']))
    rows['information']=[]
    for n in (7,9):
        ts=[r for r in read('ANATOMY_TIE_ROWS.json')['rows'] if r['n']==n];s=nominal[str(n)]
        rows['information'].append(dict(N=n,ties=len(ts),rivals=sum(r['n']==n for r in rivals),differing_characters=statistics.mean(t['best_rival_d'] for t in ts),messages=9,clocks=[0],shared_fraction=1.,mean_margin_bits=statistics.mean(t['margin_bits'] for t in ts),margin_per_character=statistics.mean(t['margin_per_character'] for t in ts),realised_gain_bits=statistics.mean(t['gain_bits'] for t in ts),expected_conditional_gain_bits=s['expected_gain_bits']))
    rows['bootstrap']=[dict(metric=k,**v) for k,v in anatomy['differences'].items()]
    rows['projection_alphabet']=[r for r in proj['pooled'] if r['cohort']=='pooled' and r['d']==9]
    rows['projection_count']=[r for r in proj['pooled'] if r['cohort']=='pooled' and r['A'] in (27,30)]
    rows['projection_by_book']=[]
    raw=read('PROJECTION_ROWS.json')['rows']
    for book in read('PROJECTION_FREEZE.json')['books']:
        A=len(book['alphabet']);rr=[r for r in raw if r['book']==book['book'] and r['A']==A]
        def pooled_d(d):
            rs=[r for r in rr if r['differing_characters']==d];den=sum(r['weighted_pairs'] for r in rs)
            return sum(r['win_rate']*r['weighted_pairs'] for r in rs)/den
        rows['projection_by_book'].append(dict(book=book['book'],language=book['language'],A=A,minimum_d_at_98=proj['threshold'][book['language']]['by_book'][str(book['book'])],win_d3=pooled_d(3),win_d9=pooled_d(9)))
    rows['validation']=read('INDEPENDENT_SCORERS.json')['rows']
    rows['catalogues']=read('CATALOGUE_REBUILD.json')['rows']
    rows['rivals']=[dict(stem=r['stem'],N=r['n'],index=r['rival_index'],d=r['differing_characters'],messages=r['message_count'],clocks=r['distinct_clocks'],shared=r['shared_prefix_characters'],unshared=r['unshared_characters'],margin_bits=r['I_margin_bits'],margin_per_character=r['margin_per_differing_character'],read_changes=r['key_witness_difference']['read_changed'],action_changes=r['key_witness_difference']['action_changed_sites'],shuffle_changes=r['key_witness_difference']['shuffle_changed_sites'],same_coefficients=r['coefficient_profiles_equal']) for r in rivals]
    return rows

def table(headers,records):
    def value(v):
        if isinstance(v,float):return f'{v:.12g}'
        if isinstance(v,(list,dict)):return canonical(v)
        return str(v)
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(value(r.get(k,'')) for k in headers)+' |' for r in records])
def render(t):
    specs=[('Ceiling and calibration','ceilings',['N','ties','I_C','I_bracket_decimal','B2_nominal_C','realised','predicted','PB_le','PB_ge','PB_two_sided','n_star','hours','disagreements']),('Rival anatomy and information','information',['N','ties','rivals','differing_characters','mean_margin_bits','margin_per_character','realised_gain_bits','expected_conditional_gain_bits']),('Whole-tie bootstrap','bootstrap',['metric','N9_minus_N7','bootstrap95']),('Alphabet transplant, nine differences','projection_alphabet',['language','A','d','win_rate','mean_margin_bits','margin_per_character']),('Full-alphabet count curve','projection_count',['language','A','d','win_rate','mean_margin_bits']),('Full alphabet, by held-out book','projection_by_book',['book','language','A','minimum_d_at_98','win_d3','win_d9']),('Independent exact scorer comparisons','validation',['stem','n','classes','exact_rational_equal']),('Native catalogue rebuilds','catalogues',['stem','n','classes','canonical_sha256','equal']),('Every saved tied rival','rivals',['stem','N','index','d','messages','clocks','shared','unshared','margin_bits','margin_per_character','read_changes','action_changes','shuffle_changes','same_coefficients'])]
    return '\n\n'.join('## '+title+'\n\n'+table(keys,t[name]) for title,name,keys in specs)+'\n'
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',default='.');args=parser.parse_args();dest=(ROOT/args.output).resolve();assert dest==ROOT or ROOT in dest.parents
    dest.mkdir(parents=True,exist_ok=True);t=build();(dest/'TABLES.json').write_text(json.dumps(t,indent=2,sort_keys=True)+'\n');(dest/'TABLES.md').write_text(render(t))
    print('tables',dest,len(t['rivals']),flush=True)
if __name__=='__main__':main()
