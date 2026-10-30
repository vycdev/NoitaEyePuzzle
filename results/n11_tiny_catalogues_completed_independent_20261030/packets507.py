"""Input-only, pinned factory closure. Never imports campaign/common/history."""
import ast, hashlib, importlib.util, json, random, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PINS={'model.py':'f5aea27a1ededc0a6dd5ddb7ee131ef086c6429977fe18135997eb01fd47e4c5','source_probability.py':'1b638c3c714cc94332d640bbfccdaecdf1b57d5cb8676964911c322cba3b9173'}
def load_factory(dest):
    deps=dest/'deps';deps.mkdir(parents=True,exist_ok=True)
    for name,h in PINS.items():
        raw=(ROOT/'generated/deps'/name).read_bytes();assert hashlib.sha256(raw).hexdigest()==h
        (deps/name).write_bytes(raw)
    spec=importlib.util.spec_from_file_location('factory507',deps/'model.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def native(packet):
    p=packet['params'];out=[p['motif_min'],p['motif_max'],*p['motif_offsets'],*p['prefix'],len(p['forks'])]
    for t,g,children in p['forks']:
        out.extend([t,len(children)])
        for ch in children:out.extend([len(ch),*ch])
    return ' '.join(map(str,[p['n'],p['a'],p['f'],p['m']]))+'\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in packet['ciphertext'])+'\n'+' '.join(map(str,out))+'\n'

def generate(dest):
    factory=load_factory(dest);rows=[]
    producer=Path('/Users/vycdev/code/NoitaEyePuzzle/results/ciphertext_only_n11_constraint_discovery_20261030')
    seals=json.loads((producer/'GENERATED_MANIFEST.json').read_text())['files']
    for i in range(12):
        tag=463000000+i;p=factory.params(6 if i<10 else 7);p['f']=max(p['a'],p['f'])
        p.update(lengths=[11]*9,a=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
        packet,discarded=factory.plant(p,tag);del discarded
        ct=packet['ciphertext']
        if i in (8,9):
            r=random.Random(tag);new=[]
            for row in ct:
                z=row[:7]
                for _ in row[7:]:
                    x=r.randrange(p['n']-1);z.append(x+(x>=z[-1]))
                new.append(z)
            ct=new
        packet=dict(tag=tag,params=p,ciphertext=ct)
        text=json.dumps(packet,sort_keys=True,separators=(',',':'))+'\n';(dest/f'packet{tag}.json').write_text(text)
        inp=native(packet).encode();h=hashlib.sha256(inp).hexdigest()
        seal=next(x for x in seals if x['path']==f'generated/tiny{tag}.native')
        assert (h,len(inp))==(seal['sha256'],seal['bytes']),('input authentication',tag)
        (dest/f'packet{tag}.native').write_bytes(inp)
        rows.append(dict(tag=tag,N=p['n'],null=i in (8,9),native_sha256=h,authenticated=True,json_sha256=hashlib.sha256(text.encode()).hexdigest()))
    (dest/'PACKETS.json').write_text(json.dumps(rows,indent=2)+'\n');return rows
if __name__=='__main__':
    print(json.dumps(generate(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'generated'),indent=2))
