from pd1086_models import *
def exclude(m,truth,ct,label):
 if not(G/'knowntext').exists():subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/pd1086_knowntext.cpp'),'-o',str(G/'knowntext')],check=True)
 packet=f'{m["n"]} {m["A"]} {len(m["actions"])}\n'+' '.join(map(str,m['bank']))+'\n'+'\n'.join(' '.join(map(str,r))for r in m['actions'])+'\n'+str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))+'\n'+' '.join(map(str,pt))for r,pt in zip(ct,truth))+'\n';p=G/f'inputs/knowntext_{label}.txt';p.write_text(packet);op=G/f'outputs/knowntext_{label}.json';o=json.loads(subprocess.check_output([str(G/'knowntext'),'120'],input=packet,text=True,timeout=150));write(op,o);return dict(**o,input=pin(p),output=pin(op),binary=pin(G/'knowntext'))
