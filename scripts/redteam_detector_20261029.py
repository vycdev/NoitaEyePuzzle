"""Independent exhaustive-start equality-pattern detector; no historical imports."""
import json, random, time, pathlib, hashlib, datetime, os
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=pathlib.Path(os.environ.get('NOITA_REDTEAM_OUT',ROOT/'results/red_team_replication_20261029'))
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'generated').mkdir(exist_ok=True)
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
def cuts_for(bodies):
    return [max([next((k for k,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y))) for y in bodies[:i]] or [0]) for i,x in enumerate(bodies)]
def detect(bodies,cuts=None):
    cuts=cuts_for(bodies) if cuts is None else cuts
    found=[]
    for i,a in enumerate(bodies):
      for j in range(i+1,len(bodies)):
        b=bodies[j]
        for s in range(cuts[i],len(a)-23):
          for t in range(cuts[j],len(b)-23):
            f={};g={};k=eq=0
            while s+k<len(a) and t+k<len(b):
              x,y=a[s+k],b[t+k]
              if (x in f and f[x]!=y) or (y in g and g[y]!=x):break
              f[x]=y;g[y]=x;eq+=x==y;k+=1
            if k<24 or k-len(f)<3 or eq*4>k:continue
            if s>cuts[i] and t>cuts[j]:
              x,y=a[s-1],b[t-1]
              if (x not in f or f[x]==y) and (y not in g or g[y]==x):continue
            found.append(dict(i=i,j=j,start=s,end=s+k,other_start=t,other_end=t+k,offset=t-s,length=k,strength=k-len(f),distinct=len(f),literal_equalities=eq,arrows=sorted([x,y] for x,y in f.items())))
    return sorted(found,key=lambda m:(m['i'],m['j'],m['offset'],m['start'],m['end']))
def save(name,x):
    (OUT/name).write_text(json.dumps(x,indent=2)+'\n')
def checkpoint(stage):
    now=time.monotonic_ns();p=OUT/'CLOCK_BASE.json'
    start_utc=os.environ.get('NOITA_REDTEAM_START_UTC','2026-10-29T00:14:14Z')
    start_epoch=datetime.datetime.fromisoformat(start_utc.replace('Z','+00:00')).timestamp()
    if not p.exists():save('CLOCK_BASE.json',dict(start_utc=start_utc,monotonic_ns=now,initial_s=max(0,time.time()-start_epoch),cap_s=14400))
    b=json.loads(p.read_text());s=b['initial_s']+(now-b['monotonic_ns'])/1e9
    x=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_s=s)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
    if s>14400:raise RuntimeError('hard cap exceeded')
    return x
if __name__=='__main__':
    checkpoint('stage1_start')
    raw=json.load(open(ROOT/'data/derived/messages.json'))
    bodies=[raw['messages'][n]['values'][1:] for n in NAMES]
    save('SAVED_BODIES.json',bodies)
    ts=time.monotonic();maps=detect(bodies);elapsed=time.monotonic()-ts
    expected=json.load(open(ROOT/'results/passage_map_group_structure_20261029/MAPS.json'))
    keys=['i','j','start','end','other_start','other_end','offset','length','strength','distinct','literal_equalities','arrows']
    norm=lambda ms:sorted([json.dumps({k:m[k] for k in keys},sort_keys=True) for m in ms])
    match=norm(maps)==norm(expected)
    save('INDEPENDENT_MAPS.json',maps)
    rng=random.Random(20261029);p=list(range(83));rng.shuffle(p)
    renamed=detect([[p[x] for x in b] for b in bodies])
    conjugated=[dict(m,arrows=sorted([p[x],p[y]] for x,y in m['arrows'])) for m in maps]
    shuffled=[rng.sample(b,len(b)) for b in bodies]
    null=detect(shuffled,[0]*9)
    save('STAGE1.json',dict(original_source_consulted=False,cuts=cuts_for(bodies),count=len(maps),exact_windows_and_maps_match=match,seconds=elapsed,renaming_count=len(renamed),conjugation_match=norm(renamed)==norm(conjugated),shuffle_count=len(null),shuffle_rule='independent within-message permutations; no prefix trim, conservative full-body scan',map_sha256=hashlib.sha256((OUT/'INDEPENDENT_MAPS.json').read_bytes()).hexdigest()))
    print((OUT/'STAGE1.json').read_text());checkpoint('stage1_done')
