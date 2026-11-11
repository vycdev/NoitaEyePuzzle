"""Independent literal-deck replay of the TCSYNC clean-path power test."""
import os
os.environ['SY1303_RESTORATION_ONLY']='1'
from sy1303_common import *

def literal(pt,key,n):
    rs=readers(n);records=[];out=[]
    for b,text in enumerate(pt):
        deck=key['q'][:];dirty=[False]*n;ct=[]
        for t,a in enumerate(text):
            y=deck[rs[a]];ct.append(y)
            records.append(dict(message=b,t=t,a=a,y=y,clean=not dirty[rs[a]],candidate=(rs[a]+t)%n))
            # Track dirtiness at sites, independently of per-card positions.
            adv=deck[1:]+deck[:1];advdirty=dirty[1:]+dirty[:1]
            table=key['T'][a]
            deck=[adv[v] for v in table]
            dirty=[advdirty[v] or i!=v for i,v in enumerate(table)]
        out.append(ct)
    return records,out

def run():
    background();clock('replay_before')
    protocol=read(R/'PROTOCOL.json');stage=read(R/'STAGE0.json')
    for p in protocol['pins']: assert pin(ROOT/p['path'])==p
    audited=[];characters=0;clean_total=0
    for row in stage['rows']:
        tag=row['tag'];p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));n=p['n'];key=ans['key']
        assert pin(ROOT/row['trace']['path'])==row['trace']
        trace,ct=literal(ans['plaintext'],key,n)
        assert trace==read(ROOT/row['trace']['path'])
        assert ct==p['ciphertext'] and certificate(p,key,ans['plaintext'])
        pos0={g:i for i,g in enumerate(key['q'])};count=0
        for o in row['oracle']:
            fixed={};dedup=set();clean_nodes=0
            for b,text in enumerate(ans['plaintext']):
                path=()
                for t,a in enumerate(text):
                    if t>=o['horizon']: break
                    path+= (a,)
                    r=trace[sum(map(len,ans['plaintext'][:b]))+t]
                    if path in dedup: continue
                    dedup.add(path)
                    if r['clean']:
                        assert (pos0[r['y']]-p['readers'][a]-t)%n==0
                        fixed[r['y']]=(p['readers'][a]+t)%n;clean_nodes+=1
            unpinned=sorted(set(range(n))-set(fixed))
            assert len(fixed)==o['linear_rank']
            assert len(fixed)+(len(unpinned)==1)==o['names_pinned']
            assert len(dedup)==o['unique_nodes'] and clean_nodes==o['clean_relations']
            assert unpinned==o['missing_glyphs']
            assert str(math.factorial(len(unpinned)))==o['oracle_assignment_count']
            witness=o['alternative_position']
            assert sorted(witness)==list(range(n))
            assert all(witness[g]==v for g,v in fixed.items())
            assert witness != [pos0[g] for g in range(n)]
        count=sum(r['clean'] for r in trace)
        assert count==row['clean'] and len(trace)-count==row['dirty']
        # A ciphertext reset fault must invalidate exact reencryption.
        broken=dict(p,ciphertext=[r[:] for r in ct]);broken['ciphertext'][1][0]=(ct[1][0]+1)%n
        assert not certificate(broken,key,ans['plaintext'])
        characters+=len(trace);clean_total+=count
        audited.append(dict(tag=tag,p=n,characters=len(trace),clean=count,oracle_names=o['names_pinned'],literal_pull_vs_push_identical=True,reset_fault_rejected=True))
    failures={n:sum(r['oracle_names']<cut for r in audited if r['p']==n) for n,cut in ((59,55),(83,77))}
    assert failures=={59:3,83:3} and stage['power_stop']
    # Baseline and controls are deliberately unrun after the explicit stop.
    dump('AUDIT',dict(status='PASS',utc=utc(),rows=audited,characters=characters,
        clean_relations_checked=clean_total,clean_relation_errors=0,pinned_files=len(protocol['pins']),
        power_stop_independently_confirmed=True,blind_estimator_calls=0,baseline_calls=0,control_calls=0,
        completion_calls=0,fresh_calls=0,solver_children_launched=0,
        excluded_scope='No full-key impossibility claim; only the requested untouched-emission linear synchronization start fails its power threshold.'))
    checkpoint('AUDIT')
    print(json.dumps(dict(status='PASS',characters=characters,clean=clean_total,pins=len(protocol['pins']))))

if __name__=='__main__': run()
