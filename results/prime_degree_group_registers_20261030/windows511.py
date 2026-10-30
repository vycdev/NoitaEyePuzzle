"""Classify detected dihedral windows using their supplied synthetic plaintext."""
from common511 import *
import collections, statistics
import study511 as S
import counters as C
def compose(f,g):return (f[0]*g[0]%83,(f[0]*g[1]+f[1])%83)
def noncomm(f,g):return compose(f,g)!=compose(g,f)
def inspect(q):
    k=q['key'];inv=[0]*83
    for i,v in enumerate(k['D']):inv[v]=i
    history=[]
    for seq in q['pt']:
        u,v=k['initial'];states=[(u,v)]
        for a in seq:u,v=u*k['alpha']%83,(v+u*k['beta'][a])%83;states.append((u,v))
        history.append(states)
    guarantee=[];elements=[];compatible=[]
    for h in q['H']:
        i,j=h['i'],h['j'];a,b=h['start'],h['other_start'];L=h['length']
        same=q['pt'][i][a:a+L]==q['pt'][j][b:b+L]
        u,v=history[i][a];w,z=history[j][b];alpha=w*pow(u,-1,83)%83;g=(alpha,(z-alpha*v)%83)
        arrows=[(inv[x],inv[y]) for x,y in h['arrows']]
        if same:assert all((g[0]*x+g[1])%83==y for x,y in arrows)
        extensions=[]
        for mult in (1,82):
            shift=(arrows[0][1]-mult*arrows[0][0])%83
            if all((mult*x+shift)%83==y for x,y in arrows):extensions.append((mult,shift))
        if same:assert extensions==[g]
        guarantee.append(same);elements.append(g if same else None);compatible.append(bool(extensions))
    maps=[dict(h['arrows']) for h in q['H']];counts=collections.Counter();pair_counts=collections.Counter()
    for i,f in enumerate(maps):
        for j,g in enumerate(maps[:i]):
            if C.is_ae(q['H'][i]) and C.is_ae(q['H'][j]):continue
            cls='both_mechanically_guaranteed' if guarantee[i] and guarantee[j] else 'one_guaranteed_one_accidental' if guarantee[i] or guarantee[j] else 'both_accidental'
            n=0
            for x in f.keys()&g.keys():
                fg=f.get(g[x]);gf=g.get(f[x])
                if fg is not None and gf is not None:n+=fg!=gf
            counts[cls]+=n
            if n:pair_counts[cls]+=1
            if n and guarantee[i] and guarantee[j]:assert noncomm(elements[i],elements[j])
    reference=C.structure_count(q['S'],q['H'])['noncommuting'];assert sum(counts.values())==reference
    return dict(trial=q['trial'],stage=q['stage'],windows=len(maps),mechanically_guaranteed_windows=sum(guarantee),accidental_windows=len(maps)-sum(guarantee),G_compatible_accidental_windows=sum(c and not g for c,g in zip(compatible,guarantee)),noncommuting_label_comparisons=dict(counts),noncommuting_window_pairs=dict(pair_counts),all_detected_noncommuting=reference)
def main():
    clock('stage4_window_provenance_before');out={}
    for stage in ('pilot','main'):
        qs=S.rows(GEN/stage/'packets.jsonl');rs=[inspect(q) for q in qs if q['id']=='D83_majority'];out[stage]=dict(rows=rs)
        for name in ('both_mechanically_guaranteed','one_guaranteed_one_accidental','both_accidental'):
            vs=[r['noncommuting_label_comparisons'].get(name,0) for r in rs];out[stage][name]=dict(total=sum(vs),median=statistics.median(vs))
        out[stage]['guaranteed_windows']=sum(r['mechanically_guaranteed_windows'] for r in rs);out[stage]['accidental_windows']=sum(r['accidental_windows'] for r in rs)
    scores=S.rows(GEN/'pilot/scores.jsonl');by={(r['id'],r['trial']):r for r in scores};trials=S.balanced(511010000,16)
    floor=S.gap([int(by['D83_majority',t]['hits']['noncommuting']) for t in trials],[int(by['K0',t]['hits']['noncommuting']) for t in trials])
    assert floor['exact_two_sided_sign_flip_p']<=.05 and floor['gap_at_least_2SE']
    save('WINDOW_PROVENANCE.json',dict(status='PASS',interpretation='Guaranteed requires identical supplied plaintext words and checks the full relativeG element. G-compatible accidental maps stay accidental. Counts use exactly the inherited per-label noncommutation statistic, excluding pairs of known opening blocks as the inherited counter does.',stages=out,pilot_binary_noncommutation_floor_audit=floor,pilot_gate_unchanged=True))
    clock('stage4_window_provenance_checkpoint')
if __name__=='__main__':main()
