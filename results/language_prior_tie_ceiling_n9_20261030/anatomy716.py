from common import *
from fractions import Fraction as F
from ideal716 import PERMS,openings,split
import sys,collections,math,random,statistics
sys.set_int_max_str_digits(0)

def deck_gauge(key):
    n=key['n'];deck=key.get('deck',list(range(n)));inv=[deck.index(i) for i in range(n)]
    return dict(n=n,read=[deck[r] for r in key['read']],S=[deck[key['S'][inv[i]]] for i in range(n)],actions=[[deck[u[inv[i]]] for i in range(n)] for u in key['actions']],pairs=[[[deck[x],deck[y]] for x,y in ps] for ps in key['pairs']])
def rename(key,name):
    ix=[name.index(a) for a in range(3)]
    return dict(key,read=[key['read'][i] for i in ix],actions=[key['actions'][i] for i in ix],pairs=[key['pairs'][i] for i in ix])
def key_difference(a,b):
    return dict(read_changed=[i for i in range(3) if a['read'][i]!=b['read'][i]],shuffle_changed_sites=[i for i,(x,y) in enumerate(zip(a['S'],b['S'])) if x!=y],action_changed_sites=[[i for i,(x,y) in enumerate(zip(u,v)) if x!=y] for u,v in zip(a['actions'],b['actions'])],swap_pair_changed=[i for i,(x,y) in enumerate(zip(a['pairs'],b['pairs'])) if x!=y],reader_bank_same=set(a['read'])==set(b['read']),read_before=a['read'],read_after=b['read'])
def qlog(x):return math.log2(x.numerator)-math.log2(x.denominator)

def anatomy():
    clock('stage4_before_anatomy');auth=read('AUTHENTICATION.json');census={r['stem']:r for r in read('CENSUS_ROWS.json')['rows']};rivals=[];ties=[]
    historical={r['stem']:r for r in json.loads((FAST/'STAGE3.json').read_text())['pooled']['rows']}
    historical.update({r['stem']:r for r in json.loads((N7/'STAGE1.json').read_text())['samples']['POS']['rows']})
    for rec in auth['records']:
        stem=rec['stem'];root=REPO/rec['root'];out=json.loads((root/f'generated/solver/{stem}.output.json').read_text());p=json.loads((root/f'generated/solver/{stem}.input.json').read_text())['params'];exact=read(f'generated/exact/{stem}.json');ti=rec['truth_index'];truth=out['rows'][ti]['plaintext'];tk=deck_gauge(out['rows'][ti]['key']);op=openings(p)
        coords=[(b,t) for b,l in enumerate(p['lengths']) for t in range(l)];local=[]
        for ix in rec['top_indices']:
            if ix==ti:continue
            row=out['rows'][ix];alt=row['plaintext'];ds=[sum(a!=perm[b] for a,b in zip(truth,alt)) for perm in PERMS];d=min(ds);name=PERMS[ds.index(d)];aligned=[name[x] for x in alt];positions=[i for i,(x,y) in enumerate(zip(truth,aligned)) if x!=y];cells=[coords[i] for i in positions];shared=sum(t<op[b] for b,t in cells)
            # Canonical witness, legal under its exact class; this is a
            # representative contrast, not a minimal or unique key perturbation.
            rk=rename(deck_gauge(row['key']),name);margin=qlog(F(exact['weights'][str(ti)])/F(exact['weights'][str(ix)]));bmargin=out['rows'][ti]['B2_log2']-row['B2_log2']
            rr=dict(stem=stem,n=rec['n'],truth_index=ti,rival_index=ix,differing_characters=d,best_naming=list(name),optimal_namings=sum(x==d for x in ds),flat_positions=positions,cells=[list(x) for x in cells],messages=sorted({b for b,t in cells}),message_count=len({b for b,t in cells}),distinct_clocks=sorted({t for b,t in cells}),shared_prefix_characters=shared,unshared_characters=d-shared,transition_types=[[truth[i],aligned[i]] for i in positions],I_margin_bits=margin,B2_margin_bits=bmargin,margin_per_differing_character=margin/d,key_witness_difference=key_difference(tk,rk),truth_coefficients=out['rows'][ti]['coefficients'],rival_coefficients=row['coefficients'],coefficient_profiles_equal=out['rows'][ti]['coefficients']==row['coefficients'])
            rivals.append(rr);local.append(rr)
        best=min(local,key=lambda r:r['I_margin_bits']);hist=historical[stem]
        ties.append(dict(stem=stem,n=rec['n'],rivals=len(local),mean_d=statistics.mean(r['differing_characters'] for r in local),best_rival_d=best['differing_characters'],margin_bits=best['I_margin_bits'],margin_per_character=best['margin_per_differing_character'],gain_bits=hist['posterior_gain_bits'],gain_per_character=hist['posterior_gain_bits']/best['differing_characters'],shared_fraction=statistics.mean(r['shared_prefix_characters']/r['differing_characters'] for r in local)))
    save('RIVAL_ROWS.json',dict(status='PASS',rows=rivals,key_difference_scope='Deck gauged to identity and best global plaintext naming; contrasts saved catalogue witnesses. S/swap decomposition and unused actions are not uniquely identified.',shared_definition='A cell is in a shared prefix iff its clock is strictly below its maximum pairwise LCP; common latent background after divergence is not called a shared prefix.'))
    save('ANATOMY_TIE_ROWS.json',dict(rows=ties))
    metrics=['mean_d','best_rival_d','margin_bits','margin_per_character','gain_bits','gain_per_character','shared_fraction'];groups={n:[t for t in ties if t['n']==n] for n in (7,9)};r=random.Random(716300000)
    values={str(n):{k:statistics.mean(t[k] for t in ts) for k in metrics} for n,ts in groups.items()};boots={k:[] for k in metrics}
    for draw in range(2000):
        sampled={n:[ts[r.randrange(len(ts))] for j in range(len(ts))] for n,ts in groups.items()}
        for k in metrics:boots[k].append(statistics.mean(t[k] for t in sampled[9])-statistics.mean(t[k] for t in sampled[7]))
    def quant(v,q):
        v=sorted(v);x=q*(len(v)-1);i=int(x);return v[i]+(v[min(i+1,len(v)-1)]-v[i])*(x-i)
    differences={k:dict(N9_minus_N7=values['9'][k]-values['7'][k],bootstrap95=[quant(boots[k],.025),quant(boots[k],.975)]) for k in metrics}
    summaries={str(n):dict(ties=len(groups[n]),rivals=sum(x['n']==n for x in rivals),distance_counts=dict(collections.Counter(str(x['differing_characters']) for x in rivals if x['n']==n)),message_count_counts=dict(collections.Counter(str(x['message_count']) for x in rivals if x['n']==n)),position_patterns=dict(collections.Counter(','.join(map(str,x['flat_positions'])) for x in rivals if x['n']==n)),all_shared=sum(x['shared_prefix_characters'] for x in rivals if x['n']==n),all_unshared=sum(x['unshared_characters'] for x in rivals if x['n']==n),same_coefficient_profile=sum(x['coefficient_profiles_equal'] for x in rivals if x['n']==n)) for n in (7,9)}
    save('ANATOMY.json',dict(status='PASS',means=values,differences=differences,summaries=summaries,bootstrap=dict(unit='whole tie; all rival rows remain bundled',draws=2000,seed=716300000,interval='percentile95%, linear quantiles'),causal_claim=False,checkpoint=clock('stage4_complete_checkpoint')))
    print(dict(means=values,differences=differences,summaries=summaries),flush=True)
if __name__=='__main__':anatomy()
