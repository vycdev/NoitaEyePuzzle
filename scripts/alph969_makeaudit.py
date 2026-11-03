"""Build the task-owned independent full-census extension before gate freeze."""
from alph969_common import *
s=(ROOT/'scripts/alph969_verify.cpp').read_text()
s=s.replace('static int A,rule,','typedef void(*emit_t)(const int*,int,int,const int*);\nstatic emit_t callback;static int current_mul,current_off;\nstatic int A,rule,')
s=s.replace('extern "C" unsigned long long verify969(const int*ct,int alpha,int which,int onlybody,double cap,unsigned long long*stats,int*best){','extern "C" unsigned long long audit969(const int*ct,int alpha,int which,int onlybody,double cap,emit_t emit,unsigned long long*stats,int*best){\n callback=emit;')
s=s.replace('if(!ok)continue;labels++;','if(!ok)continue;labels++;current_mul=m;current_off=q;')
s=s.replace('if(depth==6){legal++;return;}','if(depth==6){legal++;if(callback)callback(w,current_mul,current_off,pt);return;}')
s=s.replace('if(capped)return;nodes++;','if(capped)return;\n     int feasible=previous;for(int d=depth;d<6;d++){feasible+=(d>0&&cols[d-1]>cols[d]);if(feasible>=A)return;}\n     nodes++;')
s=s.replace('for(int c=0;c<1728;c++){nodes++;if(admissible(ct,63,c,pt,onlybody,best))legal++;}', '''for(int c=0;c<1728;c++){
     int residues[6],z=c;for(int j=5;j>=0;j--){int d=j<3?3:4;residues[j]=z%d;z/=d;}
     bool realizable=true;int previous=0;
     for(int d=0;d<6;d++){int j=cols[d],base=j<3?3:4,lo=previous+(d>0&&cols[d-1]>j);int x=lo+(residues[j]-lo%base+base)%base;if(x>=A){realizable=false;break;}previous=x;}
     if(!realizable)continue;nodes++;
     if(!admissible(ct,63,c,pt,onlybody,best))continue;
     function<void(int,int)>emitwords=[&](int depth,int previous){
      if(depth==6){legal++;if(callback)callback(w,current_mul,current_off,pt);return;}
      int j=cols[depth],base=j<3?3:4,lo=previous+(depth>0&&cols[depth-1]>j);
      for(int x=lo+(residues[j]-lo%base+base)%base;x<A;x+=base){w[j]=x;emitwords(depth+1,x);}
     };emitwords(0,0);
    }''')
# Include warmup prefix depths for independent single-body depth census.
s=s.replace('for(int b=0;b<9&&ok;b++)if(onlybody<0||onlybody==b)for(int t=0;t<4;t++)if(B[mod(initial[ct[off[b]+t]]-t)]<0){ok=false;break;}', 'for(int b=0;b<9&&ok;b++)if(onlybody<0||onlybody==b)for(int t=0;t<4;t++){if(B[mod(initial[ct[off[b]+t]]-t)]<0){ok=false;break;}best[b]=max(best[b],t+1);}')
(ROOT/'scripts/alph969_audit.cpp').write_text(s)
