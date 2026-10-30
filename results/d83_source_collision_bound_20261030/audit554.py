"""Post-main handoff audit; does not alter selection, formula, gate or verdict."""
from common554 import *
from fractions import Fraction
import collections, itertools, subprocess
from study554 import checkseal
def ratio(n,d):
    q=Fraction(n,d);return dict(numerator=q.numerator,denominator=q.denominator,value=float(q))
def run():
    clock('stage4_handoff_before');checkseal('PILOT_FREEZE.json');checkseal('MAIN_FREEZE.json')
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'seed_replay554.cjs')],cwd=ROOT,env=env(),check=True,timeout=300)
    cells=json.loads((D/'CELLS.json').read_text());rank=json.loads((D/'RANKING.json').read_text());arms=rank['selected']+['D83_majority']
    cal=[json.loads(s) for s in (G/'calibration.jsonl').read_text().splitlines()];rr=json.loads((G/'ranking_rows.json').read_text());source=[];mom=[]
    for book in range(9):
        hist=collections.Counter()
        for q in (q for q in cal if q['book']==book):
            for x,y in itertools.combinations(q['pt'],2):
                f=next(i for i,(a,b) in enumerate(zip(x,y)) if a!=b);hist[x[f],y[f]]+=1
        assert sum(hist.values())==576
        source.append(dict(book=book,fork_count=576,ordered_letter_pair_counts=[[a,b,n] for (a,b),n in sorted(hist.items())]))
        for arm in arms:
            k=next(k for k in cells if k['id']==arm and k['A']==(27 if book<3 else 30));H=list(zip(k['alpha'],k['beta']))
            collision=sum(n for (a,b),n in hist.items() if H[a]==H[b]);rows=[r for r in next(x['rows'] for x in rr if x['id']==arm) if r['book']==book]
            assert collision==sum(r['collision_forks'] for r in rows)
            mom.append(dict(id=arm,book=book,n=16,collision_mass=ratio(collision,576),collision_lower_bound_S2=ratio(sum(r['collision_lower_bound'] for r in rows),16),predicted_S2=ratio(sum(r['S2'] for r in rows),16),rotations=sum(a==1 for a in k['alpha']),reflections=sum(a==-1 for a in k['alpha']),unordered_update_noncommutations=k['N_update']))
    save('SOURCE_FORK_COUNTS.json',dict(law='finite empirical calibration source;16 groups/book,36 message pairs/group',books=source))
    save('SOURCE_MOMENTS.json',dict(rows=mom,pooled=[dict(id=arm,predicted_S2=ratio(sum(r['S2'] for r in next(x['rows'] for x in rr if x['id']==arm)),144),collision_mass=ratio(sum(r['collision_forks'] for r in next(x['rows'] for x in rr if x['id']==arm)),144*36),collision_lower_bound_S2=ratio(sum(r['collision_lower_bound'] for r in next(x['rows'] for x in rr if x['id']==arm)),144)) for arm in arms]))
    witnesses=[]
    for stage in ('pilot','main'):
        scores=[json.loads(s) for s in (G/(stage+'_scores.jsonl')).read_text().splitlines()];packets={(q['id'],q['trial']):q for q in map(json.loads,(G/(stage+'_packets.jsonl')).read_text().splitlines())}
        chosen=[(r,'same_group_corner') for r in scores if r['id'] in arms and r['corner']]
        if stage=='main':
            for arm in rank['selected']:
                r=min((r for r in scores if r['id']==arm and r['joint']),key=lambda r:r['S2']);chosen.append((r,'minimum_S2_six_floor_joint'))
        for r,kind in chosen:
            q=packets[r['id'],r['trial']]
            witnesses.append(dict(stage=stage,kind=kind,id=r['id'],trial=r['trial'],book=r['book'],S2=r['S2'],E8=r['E8'],floors={k:r[k] for k in ('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')},joint=r['joint'],source_hash=hashlib.sha256(canonical(q['pt']).encode()).hexdigest(),packet_hash=hashlib.sha256(canonical(q).encode()).hexdigest(),key=q['key'],reproduction='worker554.cjs with this trial and the frozen cell; TB3 source and namespace554000000'))
    save('WITNESSES.json',dict(scope='posthoc witness extraction; no change to selected arms, threshold or verdict',cases=witnesses))
    theory=json.loads((D/'THEORY_CHECKS.json').read_text())
    save('THEORY_COUNT_CLARIFICATION.json',dict(all_prime_group_product_checks=sum((2*p)**2 for p in (5,7,11,13)),last_prime_group_product_checks=theory['group_product_checks'],note='The original group_product_checks and relative_transition_checks fields reset at each prime and record p13 only. Every prime was checked; this is a count-label clarification, with no formula/counter/code fix or rerun.',ordered_word_pairs=sum(c['ordered_word_pairs'] for c in theory['cases']),all_prime_relative_transitions=sum(2*p*12*(2**2+3**2) for p in (5,7,11,13)),last_prime_relative_transitions=theory['relative_transition_checks']))
    clock('stage4_handoff_checkpoint')
if __name__=='__main__':run()
