"""Three frozen, input-only suffix selectors. No answer paths are accepted."""
from sl1357_common import *

def suffix_input(p,key,path):
    lines=[f'{p["n"]} {p["a"]} {len(p["ciphertext"])}',' '.join(map(str,p['readers'])),' '.join(map(str,key['q']))]
    lines.extend(' '.join(map(str,row)) for row in key['T'])
    for ct,cr in zip(p['ciphertext'],p['crib']):
        lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
    Path(path).write_text('\n'.join(lines)+'\n')

def ranked(values,ids):return sorted(ids,key=lambda x:(-values[x],x))
def take(rank,k,previous=()):
    # Frozen nonadaptive two-block schedule: new entries first, then backfill.
    return sorted(([x for x in rank if x not in previous]+[x for x in rank if x in previous])[:k])

def selections(p,out,data,seed):
    assert data['trace'] and p['a']==27
    rowcount=[0.]*p['a'];namecount=[0.]*p['n'];rowtotal=[0]*p['a'];nametotal=[0]*p['n'];onsets=[]
    for b,(cr,tr) in enumerate(zip(p['crib'],data['trace'])):
        text=tr['text'];surp=tr['surprise'];orig=tr['origin'];known=next((i for i,x in enumerate(cr) if x is None),len(cr))
        for x,r in zip(text,orig):rowtotal[x]+=1;nametotal[r]+=1
        # Two consecutive 8-character windows with mean surprisal >4.5 nats.
        onset=None
        for t in range(known,len(text)-8):
            if sum(surp[t:t+8])/8>4.5 and sum(surp[t+1:t+9])/8>4.5:
                onset=t;break
        # A suffix without sustained bad language contributes no onset evidence.
        if onset is not None:
            for t in range(max(0,onset-12),onset+1):
                weight=1./(1+onset-t)
                rowcount[text[t]]+=weight;namecount[orig[t]]+=weight
        onsets.append(dict(message=b,known=known,onset=onset,window_before=12))
    locB=[rowcount[x]/math.sqrt(max(1,rowtotal[x])) for x in range(p['a'])]
    locN=[namecount[r]/math.sqrt(max(1,nametotal[r])) for r in range(p['n'])]
    br=ranked(locB,range(1,p['a']));nr=ranked(locN,range(p['n']))
    cfB=[-1e99]*p['a'];cfN=[-1e99]*p['n']
    for row in data['rows']:cfB[row['letter']]=row['delta']
    for r,s,delta in data['name_pairs']:
        cfN[r]=max(cfN[r],delta);cfN[s]=max(cfN[s],delta)
    cbr=ranked(cfB,range(1,p['a']));cnr=ranked(cfN,range(p['n']))
    absent=[x for x in range(1,p['a']) if not any(x in cr for cr in p['crib'])]
    hbr=absent+[x for x in br if x not in absent]
    closure=name_block(p,out['key'],take(hbr,16))
    hnr=[r for r in nr if r in closure]+[r for r in nr if r not in closure]
    result={}
    for name,rr,nn in [('S-LOC',br,nr),('S-CF',cbr,cnr),('S-HYB',hbr,hnr)]:
        B=take(rr,16);N=take(nn,13)
        result[name]=dict(B=B,N=N,B2=take(rr,16,B),N2=take(nn,13,N),row_rank=rr,name_rank=nn)
    rng=random.Random(seed)
    for iteration in range(7):vb,vn=block(p,out,rng,iteration)
    return dict(selectors=result,onsets=onsets,absent=absent,hybrid_name_closure=closure,loc_row_scores=locB,loc_name_scores=locN,cf_row_scores=cfB,cf_name_scores=cfN,v2_control=dict(B=vb,N=vn,iteration=6,rule='1350 literal first ranked12-row block and uncapped name closure'),cf_status=data['status'],cf_seconds=data['seconds'],evaluated=sum(r['evaluated'] for r in data['rows']))

def worker(config):
    cfg=read(config);p=read(ROOT/cfg['packet']);out=read(ROOT/cfg['state'])
    assert set(out)=={'key','plaintext','objective','lm'}
    ni=G/'inputs'/f'{cfg["tag"]}.txt';dest=G/'outputs'/f'{cfg["tag"]}_EVIDENCE.json'
    suffix_input(p,out['key'],ni)
    timed([G/'suffix',ni,G/'lm_en.bin',dest,'180','1'],cfg['tag']+'_suffix',190)
    data=read(dest);assert [r['text'] for r in data['trace']]==out['plaintext']
    assert abs(data['projection_objective']-out['objective'])<1e-7
    got=selections(p,out,data,cfg['v2_seed']);write(G/'outputs'/f'{cfg["tag"]}_SELECTED.json',got)
    print(json.dumps(dict(tag=cfg['tag'],cf_seconds=data['seconds'],cf_status=data['status'],blocks=got['selectors'])),flush=True)

if __name__=='__main__':worker(sys.argv[1])
