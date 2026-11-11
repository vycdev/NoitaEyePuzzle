"""Zero-search restoration and independent replay of selected TCALT keys."""
from ta1302_run import *

def restore_and_replay():
    # This command does no puzzle search and has no historical campaign clock.
    for lang in ('en','fi'):
        for ext in ('npz','bin'):
            src=OLD/f'lm_{lang}.{ext}';dst=G/src.name
            if not dst.exists():shutil.copyfile(src,dst)
            assert dst.read_bytes()==src.read_bytes()
    for case in CASES:
        for role in ('inputs','answers'):
            src=OLD/role/(case+'.json');dest=G/role/src.name
            if not dest.exists():shutil.copyfile(src,dest)
            assert dest.read_bytes()==src.read_bytes()
    checked=[]
    for rec in read(R/'PROBES.json')['rows']:
        p=read(G/'inputs'/(rec['case']+'.json'));a=read(G/'answers'/(rec['case']+'.json'));rng=random.Random(rec['seed'])
        if rec['side']==0:
            T=copy.deepcopy(a['key']['T']);sites=rng.sample(range(1,27),rec['level']);replacement,_=keygen(rec['seed']+10**13,59)
            for j in sites:
                while replacement['T'][j]==T[j]:replacement,_=keygen(rng.randrange(10**15),59)
                T[j]=replacement['T'][j]
            p=dict(p,fixed_T=T)
        else:
            q=a['key']['q'][:];sites=rng.sample(range(59),rec['level']);values=[q[j] for j in sites];shuffled=values[:]
            while any(x==y for x,y in zip(shuffled,values)):rng.shuffle(shuffled)
            for j,v in zip(sites,shuffled):q[j]=v
            p=dict(p,fixed_q=q)
        assert sites==rec['sites'];ip=G/'inputs'/(rec['tag']+'.json')
        if ip.exists():assert read(ip)==p
        else:write(ip,p)
        assert pin(ip)==rec['input']
        row=read(R/('GRADE_'+rec['tag']+'.json'))['row'];got=grade(p,row['selected_key'],a)
        for k,v in got.items():
            if k=='objective':assert abs(v-row[k])<1e-7
            else:assert v==row[k]
        checked.append(rec['tag'])
    print(json.dumps(dict(status='PASS',solver_calls=0,selected_keys=len(checked),exact_character_score_checks=1027*len(checked),
      scope='Regenerates every basin input from frozen seeds and independently replays every selected key; full timed raw SAT/soft outputs are not regenerated.')))

if __name__=='__main__':restore_and_replay()
