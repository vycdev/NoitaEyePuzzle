"""Prospective ACTDEC improvement: eager forced events and full Hall filtering."""
from ad1238_common import *
s=(ROOT/'scripts/ad1238_solver.cpp').read_text()
s=s.replace('if(strong&&!matching(s))return false;return true;','if(strong){bool gac=false;if(!regin(s,gac))return false;if(gac)return propagate(s,false);}return true;')
pos=s.index(' bool propagate(')
s=s[:pos]+''' bool regin(State&s,bool&changed){
  array<int,83>owner;if(!matching(s,&owner))return false;
  array<int,83>index,low,component;array<bool,83>on{};index.fill(-1);vector<int>stack;int tick=0,ncomp=0;
  auto visit=[&](auto&&self,int g)->void{index[g]=low[g]=tick++;stack.push_back(g);on[g]=true;for(int x=0;x<83;++x)if(s.d[g].has(x)){int q=owner[x];if(index[q]<0){self(self,q);low[g]=min(low[g],low[q]);}else if(on[q])low[g]=min(low[g],index[q]);}if(low[g]==index[g]){while(true){int q=stack.back();stack.pop_back();on[q]=false;component[q]=ncomp;if(q==g)break;}++ncomp;}};
  for(int g=0;g<83;++g)if(index[g]<0)visit(visit,g);
  for(int g=0;g<83;++g)for(int x=0;x<83;++x)if(s.d[g].has(x)&&component[g]!=component[owner[x]]){s.d[g].del(x);changed=true;++domain_cuts;}
  return true;
 }
 bool settle(State&s){
  while(true){int chosen=-1,z=-1;for(int b=0;b<9;++b)if(s.pos[b]<lens[b]){auto cand=candidates(s,b);if(cand.empty())return false;if(cand.size()==1&&(chosen<0||s.pos[b]<s.pos[chosen])){chosen=b;z=cand[0];}}if(chosen<0)return true;if(!advance(s,chosen,z))return false;}
 }
''' + s[pos:]
s=s.replace('int t=s.pos[b],cl=cid[b][t];bool change=false;','int t=s.pos[b],cl=cid[b][t];bool fresh=s.val[cl]==255;bool change=false;')
s=s.replace('return propagate(s,at[b][s.pos[b]]>=0||(nodes%64==0));','return propagate(s,fresh||at[b][s.pos[b]]>=0||(nodes%64==0));')
s=s.replace('widths[0]=256;widths[1]=768;widths[2]=1536;','widths[0]=512;widths[1]=2048;widths[2]=8192;')
s=s.replace('if(!propagate(*init,true)){root_bad=true;return;}','if(!propagate(*init,true)||!settle(*init)){root_bad=true;return;}')
s=s.replace('for(int done=0;done<=total&&!cur.empty();++done){maxdepth=max(maxdepth,done);','for(int layer=0;layer<=nvar&&!cur.empty();++layer){')
s=s.replace('auto&s=*sp;if(done==total)', 'auto&s=*sp;int done=accumulate(s.pos.begin(),s.pos.end(),0);maxdepth=max(maxdepth,done);if(done==total)')
s=s.replace('if(!advance(*q,chosen,z))continue;','if(!advance(*q,chosen,z)||!settle(*q))continue;')
(ROOT/'scripts/ad1238_solver_r1.cpp').write_text(s)
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ad1238_solver_r1.cpp'),'-o',str(G/'solver_r1')],check=True)
# Exhaustive six-card naming checks, embedded in the exact compiled implementation.
s=(ROOT/'scripts/ad1238_solver_r1.cpp').read_text()
test=r'''int selftest(){uint32_t rng=1238;for(int trial=0;trial<200;++trial){Engine e;State s;array<Bits,6>allowed;for(int g=0;g<83;++g)s.d[g]=single(g);for(int g=0;g<6;++g){s.d[g]={0,0};for(int x=0;x<6;++x){rng=1664525u*rng+1013904223u;if((rng>>27)%3)s.d[g].set(x);}allowed[g]=s.d[g];}array<int,6>p{0,1,2,3,4,5};array<Bits,6>support;for(auto&b:support)b={0,0};int count=0;do{bool ok=true;for(int g=0;g<6;++g)if(!allowed[g].has(p[g]))ok=false;if(ok){++count;for(int g=0;g<6;++g)support[g].set(p[g]);}}while(next_permutation(p.begin(),p.end()));bool changed=false;bool sat=e.regin(s,changed);if(sat!=(count>0))return 10;if(sat)for(int g=0;g<6;++g)if(!(s.d[g]==support[g]))return 11;}cout<<"REGIN_EXHAUSTIVE_200_PASS\n";return 0;}
'''
s=s.replace('int main(int argc,char**argv){if(argc!=4)return 2;',test+'int main(int argc,char**argv){if(argc==2&&string(argv[1])=="selftest")return selftest();if(argc!=4)return 2;')
(ROOT/'scripts/ad1238_solver_r1.cpp').write_text(s)
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ad1238_solver_r1.cpp'),'-o',str(G/'solver_r1')],check=True)
p=subprocess.run([str(G/'solver_r1'),'selftest'],capture_output=True,text=True,check=True);dump('REGIN_CHECKS1238',dict(utc=utc(),cases=200,exhaustive_permutations_each=720,status='PASS',stdout=p.stdout,source=pin(ROOT/'scripts/ad1238_solver_r1.cpp'),binary=pin(G/'solver_r1')))
