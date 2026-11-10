"""Fresh synthetic decoder rounds for the single matching-card bridge prior."""
from ot1240_run import *

def build(round_number=0,change='single_card'):
 clock('tail_build');disk('tail_build');assert not read(R/'GATE1240.json')['summary'][0]['powered']
 if round_number==0:
  s=(ROOT/'scripts/ot1240_solver.cpp').read_text()
  block="   if(s.captured>>bi[0]&1){if(!capture(s,bi[1],s.snap[bi[0]]))return false;}\n   if(s.captured>>bi[1]&1){if(!capture(s,bi[0],s.snap[bi[1]]))return false;}"
  assert block in s;s=s.replace(block,'   // Single-card bridge: retain separate prefix decks; the shared anchor\n   // read and injective naming enforce only the selected matching card.')
  s=s.replace('if((nodes&127)!=0)return stopped;','')
  s=s.replace('// Equal prefix products transfer the entire anchor state before other body arrival.','// No full prefix-product transfer is legal in this source prior.')
 else:s=(ROOT/'scripts'/f'ot1240_solver_single{round_number-1}.cpp').read_text()
 if change=='eager_forced':
  old='auto&s=*sp;if(done==total)'
  new='auto&s=*sp;bool forced_bad=false;while(true){int fb=-1,fz=-1;for(int b=0;b<9;++b)if(s.pos[b]<lens[b]){auto cc=candidates(s,b);if(cc.empty()){forced_bad=true;break;}if(cc.size()==1){fb=b;fz=cc[0];break;}}if(forced_bad||fb<0)break;if(!advance(s,fb,fz)){forced_bad=true;break;}if(timed())break;}if(forced_bad||stopped)continue;int completed=0;for(int b=0;b<9;++b)completed+=s.pos[b];maxdepth=max(maxdepth,completed);if(completed==total)'
  assert old in s;s=s.replace(old,new)
 elif change=='bridge_first':
  old='int b=(off+restart*3)%9;'
  new='int order[9]={5,7,4,6,8,3,0,1,2};int b=order[(off+restart*3)%9];'
  assert old in s;s=s.replace(old,new)
 elif change.startswith('width:'):
  values=change.split(':')[1];old=re.search(r'int widths\[3\]=\{[^}]+\}',s)[0];s=s.replace(old,'int widths[3]={'+values+'}')
 elif change.startswith('rank:'):
  value=change.split(':')[1];old=re.search(r's\.rank=s\.score\+\(variant==0\?[^;]+;',s)[0];s=s.replace(old,'s.rank=s.score+'+value+'*s.known;')
 elif change=='progress_normalized':
  # Beam states after eager saturation have unequal completed lengths. Compare
  # mean log likelihood, then prefer longer exact decoded prefixes gently.
  s=s.replace('s.rank=s.score+(variant==0?2.8:variant==1?3.1:2.5)*s.known;','s.rank=s.score/max(1,s.known)+0.002*s.known;')
 elif change!='single_card':raise ValueError(change)
 source=ROOT/'scripts'/f'ot1240_solver_single{round_number}.cpp';source.write_text(s);binary=G/f'solver_single{round_number}';subprocess.run(['clang++','-O3','-std=c++17',str(source),'-o',str(binary)],check=True,env=os.environ.copy());dump(f'TAIL_CHANGE{round_number}_1240',dict(utc=utc(),round=round_number,change=change,source=pin(source),binary=pin(binary),base=pin(ROOT/'scripts'/('ot1240_solver.cpp'if round_number==0 else f'ot1240_solver_single{round_number-1}.cpp')),note='Each later round freezes exactly one search change and uses new plants; no graded packet rerun or source-prior retuning.'))
 controls(binary.name)

def freeze_tail(round_number=0,rungs=('OT12','20','0'),cap=300):
 clock('tail_freeze');name='TAIL'+str(round_number);solver='solver_single'+str(round_number);seed=1240003000000+round_number*100000
 assert seed+20000<=1240009999999
 freeze_stage(name,seed,solver,rungs,single=True,cap=cap)

if __name__=='__main__':
 if sys.argv[1]=='build':build(int(sys.argv[2]),sys.argv[3])
 elif sys.argv[1]=='freeze':freeze_tail(int(sys.argv[2]),tuple(sys.argv[3].split(','))if len(sys.argv)>3 else('OT12','20','0'))
 elif sys.argv[1]=='stage':stage('TAIL'+sys.argv[2],'solver_single'+sys.argv[2])
