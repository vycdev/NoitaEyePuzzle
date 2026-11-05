"""Replay synthetic source/key/null seeds without running the puzzle solver."""
from rd1039_model import *
from rd1039_nulls import null
def main():
    clock('closeout_seed_replay_before')
    context=dict(random=random,itertools=itertools,collections=collections,GEN=G,LENGTHS=L,SHAPE=SHAPE)
    tree=ast.parse((ROOT/'scripts/rt1023_sources.py').read_text())
    context['COPIES']=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPIES' for t in n.targets))
    definitions(ROOT/'scripts/rt1023_sources.py',['target_lcp','lcp','plant_text'],context)
    jobs=read(R/'PILOT_INPUT_SEAL1039.json')['jobs'];source=context['plant_text'];matches=[]
    for j in range(8):
        bid=[56600,56601][j%2];text,prov=source(bid,27,1039200000+j)
        rng=random.Random(1039210000+j);q=list(range(83));rng.shuffle(q)
        w=[rng.randrange(27),rng.randrange(27),rng.randrange(1,27) if j<4 else 0,rng.randrange(1,56) if j<4 else 0]
        ct=physical(83,27,w,q,text=text)[1];cr=[b[:s] for b,s in zip(text,SHAPE)]
        assert read(G/f'answers/pilot{j}.json')==dict(w=w,q=q,text=text,ct=ct,source=prov)
        for job in [x for x in jobs if x['case']==j]:
            p=job['packet'];assert sha(p['path'])==p['sha256'];expected=packet(ct,cr)
            if job['kind']=='wrong':
                wrong,_=source(bid,27,1039220000+4*j+job['index']);expected['cr']=[b[:s] for b,s in zip(wrong,SHAPE)]
            elif job['kind']=='null':
                child,cert=null(ct,1039230000+4*j+job['index']);expected['ct']=child
                cp=job['certificate'];assert sha(cp['path'])==cp['sha256'] and read(cp['path'])==cert
            assert read(p['path'])==expected;matches.append(p)
    parent=read(G/'answers/truth0.json')['ct']
    for i,p in enumerate(read(R/'PRICING1039.json')['nulls']):
        z=read(p['path']);ct,c=null(parent,1039140000+i)
        assert z['ct']==ct and z['cert']==c
    write(R/'REPRODUCE1039.json',dict(status='PASS',source_key_parents=8,wrong_opening_sources=32,
          native_input_packets=72,null_seed_replays=52,matching_packets=len(matches),
          seeds='1039200000+j;1039210000+j;1039220000+4*j+i;1039230000+4*j+i;price1039140000+i',
          scope='Exact repetitions of already counted synthetic fixtures; no new cases, no extra statistical power, no puzzle solver or Eye contact.'))
    clock('closeout_seed_replay_complete',parents=8,packets=72,nulls=52)
if __name__=='__main__':main()
