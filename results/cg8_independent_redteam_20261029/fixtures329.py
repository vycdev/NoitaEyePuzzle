#!/usr/bin/env python3
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import measure329 as M,runner329 as R
from toy329 import key

def make(mode):
 n=83;read=[0,1,2,3];S=list(range(n))
 for i in read:S[i],S[i+4]=S[i+4],S[i]
 active=S.copy();active[0],active[4]=active[4],active[0];actions=[S,S,S,active]
 k={'id':'CG8','deck':list(range(n)),'read':read,'actions':actions}
 common=[1+(i%2) for i in range(150)];pt=[common[:length] for length in M.SIZES]
 if mode=='equal':pt[1][24]=0
 else:pt[0][24]=0;pt[1][24]=3
 def emit(word):
  d=list(range(n));out=[]
  for a in word:out.append(d[read[a]]);d=[d[p] for p in actions[a]]
  return out
 ct=list(map(emit,pt));return {'id':'CG8','trial':329000100+(mode=='unequal'),'pt':pt,'S':ct,'key':k,'H':[]}
def main():
 R.clock('physical fixture start');out=[]
 for mode in ['equal','unequal']:
  p=R.G/('fixture_'+mode+'.json');p.write_text(json.dumps(make(mode))+'\n');q=json.loads(p.read_text());tr,g,u=M.physical(q);s=M.score(q);w=M.run_states(q,tr,s['runs']);report={'score':s,'witnesses':w,'guard':g,'universal_guard':u};(R.G/('fixture_'+mode+'_report.json')).write_text(json.dumps(report)+'\n');loaded=json.loads((R.G/('fixture_'+mode+'_report.json')).read_text());assert loaded['score']['run13'];assert any((v['onset_support']==0)==(mode=='equal') for v in loaded['witnesses']);out.append({'mode':mode,'runs':len(w),'zero_guard':g==0,'first_pair_onset_support':[v['onset_support'] for v in w if (v['i'],v['j'])==(0,1)]})
 R.write(R.P/'FIXTURES.json',out);R.clock('physical fixture checkpoint');print(json.dumps(out))
if __name__=='__main__':main()
