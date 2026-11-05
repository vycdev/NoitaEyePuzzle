from pd1086_models import *
def exclude(m,truth,ct,label):
 if not(G/'knowntext').exists():subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/pd1086_knowntext.cpp'),'-o',str(G/'knowntext')],check=True)
 packet=f'{m["n"]} {m["A"]} {len(m["actions"])}\n'+' '.join(map(str,m['bank']))+'\n'+'\n'.join(' '.join(map(str,r))for r in m['actions'])+'\n'+str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))+'\n'+' '.join(map(str,pt))for r,pt in zip(ct,truth))+'\n';p=G/f'inputs/knowntext_{label}.txt';p.write_text(packet);op=G/f'outputs/knowntext_{label}.json';o=json.loads(subprocess.check_output([str(G/'knowntext'),'120'],input=packet,text=True,timeout=150));write(op,o);return dict(**o,input=pin(p),output=pin(op),binary=pin(G/'knowntext'))

def qualify():
 rows=[]
 for n in [7,8]:
  m=recipe('H27',n,3);seed=1086025000+n;rng=random.Random(seed);sigma=list(range(n));rng.shuffle(sigma);h=classes(m,seed);pt=[[rng.randrange(3)for _ in range(13)]for _ in range(3)];pt[1][0]=pt[0][0];ct=encode(m,pt,sigma,h);positive=exclude(m,pt,ct,f'control_positive{n}');bad=copy.deepcopy(ct);bad[1][0]=(bad[0][0]+1)%n;negative=exclude(m,pt,bad,f'control_negative{n}');assert positive['status']=='SAT'and negative['status']=='EMPTY';rows.append(dict(n=n,seed=seed,positive=positive,negative=negative,negative_proof='Same first source letter and common reset must emit the same glyph under every Hmap and initial naming.'))
 write(R/'KNOWN_TEXT_CONTROLS1086.json',dict(status='PASS',rows=rows,source=pin(ROOT/'scripts/pd1086_knowntext.cpp'),wrapper=pin(Path(__file__)),scope='Exact Hmap/initialnaming knowntext feasibility, not a recovery gate.'))
