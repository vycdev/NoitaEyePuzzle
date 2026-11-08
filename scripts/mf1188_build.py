"""Reproducible LPFRONT build from the pinned BINACT source, preserving its core."""
from mf1188_common import *
def source():
 s=(ROOT/'scripts/bk1184_solver.cpp').read_text()
 s=s.replace('Exact two-action Noita puzzle decoder','Exact reset-frontier Noita puzzle decoder')
 s=s.replace('U h0,h1;', 'array<U,3> hv;')
 s=s.replace('int N,A,B,kind,P,L,mutant=0,hmutant=0;', 'int N,A,B,F,kind,P,L,K=2,reset=49,joinmutant=0,resetfault=0,hybrid=0,mutant=0,hmutant=0; vector<int> fb,end,origin,prior; long long joins=0,joinRejects=0,buckets=0,bucketCaps=0;')
 s=s.replace('array<Saved,9> s;', 'array<Saved,18> s;')
 s=s.replace('U req[2][83][83]{},h0=0,h1=0;', 'U req[3][83][83]{};array<U,3> hv{};')
 s=s.replace('return {dt.size(),rt.size(),h0,h1};','return {dt.size(),rt.size(),hv};').replace('h0=m.h0;h1=m.h1;', 'hv=m.hv;')
 a=s.index(' vector<int> table(int b){');b=s.index(' bool hall(){',a)
 s=s[:a]+''' bool join(int f){
  // Reset is an overwrite, not equality with the discarded prefix phase.
  // Both segments share q, req and hv. The suffix starts at the reset image.
  if(joinmutant)return true;
  int b=fb[f];if(f>=B&&origin[f]!=(reset-align[b]%P+P)%P){joinRejects++;return false;}
  if(f<B&&s[f].pos==reset&&B+f<F){joins++;if(origin[B+f]!=(reset-align[b]%P+P)%P){joinRejects++;return false;}}
  return true;
 }
 vector<int> table(int f){return maps[fb[f]][s[f].pos>=reset][s[f].j];}
 void advance(int f,int v){s[f].j=(s[f].j+1+v)%P;s[f].pos++;}
 U other(int v){U z=0;for(int w=0;w<K;w++)if(w!=v)z|=hv[w];return z;}
''' +s[b:]
 a=s.index(' bool propagate(){');b=s.index(' bool look(',a)
 s=s[:a]+''' bool propagate(){
  bool change=true;while(change){change=false;auto nh=hv;array<int,83> one;one.fill(-1);
   for(int g=0;g<N;g++){
    Bits d=q[g];array<U,3> common;common.fill((U(1)<<A)-1);
    for(Bits z=d;z;z&=z-1){int x=bit(z);bool bad=false;for(int v=0;v<K;v++){
     if(req[v][g][x]&other(v))bad=true;
     for(int w=0;w<v;w++)if(req[v][g][x]&req[w][g][x])bad=true;
    }if(bad)d&=~(Bits(1)<<x);}
    if(!d)return false;if(d!=q[g]){setq(g,d);change=true;}
    for(Bits z=d;z;z&=z-1){int x=bit(z);for(int v=0;v<K;v++)common[v]&=req[v][g][x];}
    for(int v=0;v<K;v++)nh[v]|=common[v];
    if(!mutant&&pc(d)==1){int x=bit(d);if(one[x]>=0)return false;one[x]=g;}
   }
   for(int v=0;v<K;v++)for(int w=0;w<v;w++)if(nh[v]&nh[w])return false;
   if(nh!=hv){hv=nh;change=true;}
   if(!mutant)for(int g=0;g<N;g++)if(pc(q[g])>1){Bits d=q[g];for(int x=0;x<N;x++)if(one[x]>=0)d&=~(Bits(1)<<x);if(!d)return false;if(d!=q[g]){setq(g,d);change=true;}}
  }
  return hall();
 }
 // Injective phase charts give one letter per candidate coordinate.
 // Every consumed occurrence adds its reusable step requirement at that coordinate.
 Bits support(int f,int v,const vector<int>&T){
  int b=fb[f],g=ct[b][s[f].pos],cr=crib.empty()?-1:crib[b][s[f].pos];Bits d=0;
  for(int a=0;a<A;a++)if((cr<0||a==cr)&&!(other(v)&(U(1)<<a))){int x=T[a];bool bad=false;for(int w=0;w<K;w++)if(w!=v&&(req[w][g][x]&(U(1)<<a)))bad=true;if(!bad&&(q[g]&(Bits(1)<<x)))d|=Bits(1)<<x;}
  return d;
 }
 bool push(int f,int v){
  auto T=table(f);int g=ct[fb[f]][s[f].pos];Bits d=support(f,v,T);if(!d)return false;setq(g,d);
  for(int a=0;a<A;a++)if(d&(Bits(1)<<T[a]))setreq(v,g,T[a],req[v][g][T[a]]|(U(1)<<a));
  if(!propagate())return false;advance(f,v);return join(f);
 }
''' +s[b:]
 s=s.replace('s[b].pos==(int)ct[b].size()', 's[b].pos==end[b]').replace('v<2;v++','v<K;v++')
 s=s.replace('put(h0);put(h1);','for(int v=0;v<K;v++)put(hv[v]);')
 s=s.replace('for(int b=0;b<B;b++){put(s[b].pos);put(s[b].j);if(kind)for(int x=0;x<N;x++)k.push_back(char(s[b].D[x]));}', 'for(int f=0;f<F;f++){put(s[f].pos);put(s[f].j);put(origin[f]);put(end[f]);}')
 s=s.replace('if(req[0][g][x]||req[1][g][x]){k.push_back(char(g));k.push_back(char(x));put(req[0][g][x]);put(req[1][g][x]);}', 'bool any=false;for(int v=0;v<K;v++)any|=req[v][g][x]!=0;if(any){k.push_back(char(g));k.push_back(char(x));for(int v=0;v<K;v++)put(req[v][g][x]);}')
 s=s.replace('for(int a=0;a<A;a++)h[a]=(h1>>a)&1;', 'for(int a=0;a<A;a++){h[a]=0;for(int v=0;v<K;v++)if((hv[v]>>a)&1)h[a]=v;}')
 s=s.replace('if(!kind&&t==49)j=(49-align[b]%P+P)%P;', 'if(t==reset)j=(reset-align[b]%P+P)%P;')
 s=s.replace('maps[b][t>=49][j][z]', 'maps[b][t>=reset][j][z]')
 a=s.index('  if(enumerate)for(int a=0;a<A;a++)if(!((h0|h1)')
 b=s.index('  return leaf();',a)
 s=s[:a]+'''  U fixed=0;for(int v=0;v<K;v++)fixed|=hv[v];
  if(enumerate)for(int a=0;a<A;a++)if(!(fixed&(U(1)<<a))){for(int v=0;v<K;v++){Mark m=mark();hv[v]|=U(1)<<a;if(finish())return true;undo(m);}return false;}
''' +s[b:]
 s=s.replace('for(int b=0;b<B;b++)bestpos.push_back(s[b].pos);','for(int f=0;f<F;f++)bestpos.push_back(s[f].pos-(f<B?0:reset));')
 s=s.replace('maxh=max(maxh,__builtin_popcount(h0|h1));','U fixed=0;for(int v=0;v<K;v++)fixed|=hv[v];maxh=max(maxh,__builtin_popcount(fixed));')
 s=s.replace('int b=-1,bc=3,sc=1000;for(int z=0;z<B;z++)if(s[z].pos<(int)ct[z].size())', 'int b=-1,bc=K+1,sc=1000;for(int z=0;z<F;z++)if(s[z].pos<end[z])')
 s=s.replace('ct=data;crib=cr;B=ct.size();h0=h1=0;', 'ct=data;crib=cr;B=ct.size();F=2*B;hv.fill(0);')
 s=s.replace('for(int b=0;b<B;b++){s[b]=Saved{};iota(s[b].D.begin(),s[b].D.end(),0);}', '''fb.resize(F);end.resize(F);origin.resize(F);
  for(int f=0;f<F;f++){int b=f%B;fb[f]=b;s[f]=Saved{};origin[f]=f<B?0:(reset-align[b]%P+P+resetfault)%P;s[f].j=origin[f];s[f].pos=f<B?0:min(reset,(int)ct[b].size());end[f]=f<B?min(reset,(int)ct[b].size()):ct[b].size();}''')
 s=s.replace('for(int a=0;a<A;a++)(suppliedH[a]?h1:h0)|=U(1)<<a;', 'for(int a=0;a<A;a++)if(suppliedH[a]>=0)hv[suppliedH[a]]|=U(1)<<a;')
 s=s.replace('if(hmutant)h0=(U(1)<<A)-1;', 'if(hmutant)hv[0]=(U(1)<<A)-1;')
 s=s.replace('try{if(propagate())dfs(0);}', 'try{bool ok=true;for(int f=0;f<F;f++)if(end[f]>s[f].pos||f<B)ok=ok&&join(f);if(ok&&propagate())dfs(0);}')
 s=s.replace('e.enumerate=en;e.ALL=', 'in>>e.K>>e.reset>>e.joinmutant>>e.resetfault>>e.hybrid;e.prior=rv(in);e.enumerate=en;e.ALL=')
 # An explicit broken join diagnostic can stop at its segment-consistent key.
 s=s.replace('  // Literal physical replay', '''  if(joinmutant&&resetfault&&!enumerate){ans.status=1;ans.sigma=sig;ans.h=h;ans.pt=crib;return true;}
  // Literal physical replay''')
 # h-first disjoint buckets, each timed; capping any bucket prevents UNSAT claims.
 s=s.replace('if(!fd)r=e.run(data,crib);else{', '''if(!fd&&e.hybrid){
  auto global=e.deadline;auto original=e.suppliedH;int bits=min(e.hybrid,(int)e.prior.size());bool capped=false;int count=1<<bits;
  for(int mask=0;mask<count;mask++){
   if(chrono::steady_clock::now()>=global){capped=true;break;}
   e.suppliedH=original.empty()?vector<int>(e.A,-1):original;bool conflict=false;
   for(int z=0;z<bits;z++){int a=e.prior[z],v=(mask>>z)&1;if(e.suppliedH[a]>=0&&e.suppliedH[a]!=v)conflict=true;e.suppliedH[a]=v;}
   if(conflict)continue;e.buckets++;e.deadline=min(global,chrono::steady_clock::now()+chrono::milliseconds(max(1L,(long)(1000*e.seconds/count))));
   auto z=e.run(data,crib);if(z.status==1){r=z;break;}if(z.status==2){capped=true;e.bucketCaps++;}
  }
  e.deadline=global;if(r.status!=1)r.status=capped?2:0;
 }else if(!fd)r=e.run(data,crib);else{''')
 s=s.replace('out<<",\\\"invalid_leaf_namings\\\":"<<e.invalidLeaves;', 'out<<",\\\"join_checks\\\":"<<e.joins<<",\\\"join_rejections\\\":"<<e.joinRejects<<",\\\"hybrid_buckets\\\":"<<e.buckets<<",\\\"hybrid_capped_buckets\\\":"<<e.bucketCaps<<",\\\"invalid_leaf_namings\\\":"<<e.invalidLeaves;')
 return s
if __name__=='__main__':
 p=ROOT/'scripts/mf1188_solver.cpp';p.write_text(source());os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(p),'-o',str(G/'mf1188_solver')])
