"""All-cell phase support added to the frozen LPFRONT puzzle search."""
from pp1191_common import *
def source():
 s=(ROOT/'scripts/mf1188_probe.cpp').read_text()
 s=s.replace('Exact reset-frontier Noita puzzle decoder','Exact all-cell phase-domain Noita puzzle decoder')
 s=s.replace('int N,A,B,F,kind,P,L,', 'int phaseOff=0,overA=-1;long long phaseCalls=0,phaseCells=0,phaseRounds=0;int maxSingleton=0,lastSingleton=0,rootSingleton=0;double phaseSeconds=0; int N,A,B,F,kind,P,L,')
 s=s.replace(' bool propagate(){',' bool naming_propagate(){',1)
 start=s.index(' // Injective phase charts')
 s=s[:start]+r'''
 // Each pass computes all legal local (phase,letter,step) tuples, intersects
 // forward and backward reachability, then projects necessary q/h support.
 // Correlations between different occurrences are relaxed, never invented.
 bool phasepass(){
  phaseCalls++;check();auto tick=chrono::steady_clock::now();
  array<Bits,83> nq=q;auto nh=hv;int singles=0;
  struct Cell {array<array<U,3>,13> t{};};
  for(int f=0;f<F;f++){
   int b=fb[f],st=f<B?0:min(reset,(int)ct[b].size()),n=end[f]-st;
   if(!n)continue;
   vector<Cell> cells(n);vector<U> fw(n+1),bw(n+1);
   for(int i=0;i<n;i++){
    int t=st+i,g=ct[b][t],cr=crib.empty()?-1:crib[b][t];
    for(int j=0;j<P;j++)for(int a=0;a<A;a++)if(cr<0||a==cr){
     if(overA==a&&b==0&&t==0&&j==0)continue; // test-only lost valid support
     int x=maps[b][t>=reset][j][a];if(!(q[g]&(Bits(1)<<x)))continue;
     U ab=U(1)<<a;
     for(int v=0;v<K;v++){
      bool bad=other(v)&ab;
      for(int w=0;w<K;w++)if(w!=v&&(req[w][g][x]&ab))bad=true;
      if(!bad)cells[i].t[j][v]|=ab;
     }
    }
   }
   fw[0]=U(1)<<origin[f];
   for(int i=0;i<n;i++){
    if(st+i==s[f].pos)fw[i]&=U(1)<<s[f].j;
    if(!fw[i])return false;
    for(int j=0;j<P;j++)if(fw[i]&(U(1)<<j))for(int v=0;v<K;v++)
     if(cells[i].t[j][v])fw[i+1]|=U(1)<<((j+1+v)%P);
   }
   if(st+n==s[f].pos)fw[n]&=U(1)<<s[f].j;
   if(!fw[n])return false;bw[n]=fw[n];
   for(int i=n-1;i>=0;i--){
    for(int j=0;j<P;j++)if(fw[i]&(U(1)<<j))for(int v=0;v<K;v++)
     if((bw[i+1]&(U(1)<<((j+1+v)%P)))&&cells[i].t[j][v])bw[i]|=U(1)<<j;
    if(!bw[i])return false;
   }
   for(int i=0;i<n;i++){
    int t=st+i,g=ct[b][t];Bits coordinates=0;U letters=0,steps=0;int pairs=0;
    for(int j=0;j<P;j++)if(bw[i]&(U(1)<<j)){
     U la=0;
     for(int v=0;v<K;v++)if(bw[i+1]&(U(1)<<((j+1+v)%P))){
      U aa=cells[i].t[j][v];if(aa)steps|=U(1)<<v;la|=aa;
     }
     pairs+=__builtin_popcount(la);letters|=la;
     for(U aa=la;aa;aa&=aa-1){int a=__builtin_ctz(aa);coordinates|=Bits(1)<<maps[b][t>=reset][j][a];}
    }
    if(!coordinates)return false;nq[g]&=coordinates;if(!nq[g])return false;
    if(pairs==1)singles++;
    // An optional letter cannot restrict that letter's reusable step.
    // When the letter is forced, every transition supports its remaining steps.
    if(__builtin_popcount(letters)==1&&__builtin_popcount(steps)==1){
     int a=__builtin_ctz(letters),v=__builtin_ctz(steps);nh[v]|=U(1)<<a;
    }
   }
   phaseCells+=n;
  }
  for(int v=0;v<K;v++)for(int w=0;w<v;w++)if(nh[v]&nh[w])return false;
  for(int g=0;g<N;g++)setq(g,nq[g]);hv=nh;
  lastSingleton=singles;maxSingleton=max(maxSingleton,singles);
  if(phaseCalls==1)rootSingleton=singles;
  phaseSeconds+=chrono::duration<double>(chrono::steady_clock::now()-tick).count();return true;
 }
 bool propagate(){
  if(phaseOff)return naming_propagate();
  while(true){phaseRounds++;auto before=dt.size();auto oldh=hv;
   if(!naming_propagate()||!phasepass())return false;
   if(before==dt.size()&&oldh==hv)return hall();
  }
 }
''' +s[start:]
 s=s.replace('int phaseOff=0,overA=-1;', 'int phaseOff=0,overA=-1;') if False else s
 s=s.replace('vector<int> fb,end,origin,prior;', 'vector<int> fb,end,origin,prior;vector<int> anchors;')
 # Order only the K original branches, retaining every choice and all MRV ties.
 order=r''' vector<int> action_order(int f){
  vector<int> order(K);iota(order.begin(),order.end(),0);vector<int> score(K,0);
  for(int z=0;z+4<(int)anchors.size();z+=5)for(int side=0;side<2;side++){
   int b=anchors[z+(side?2:0)],start=anchors[z+(side?3:1)],c=anchors[z+(side?0:2)],otherStart=anchors[z+(side?1:3)],len=anchors[z+4];
   if(fb[f]!=b)continue;int off=s[f].pos-start;if(off<0||off>=len)continue;
   int t=otherStart+off,peer=(t>=reset?B:0)+c;
   if(peer==f||peer>=F||s[peer].pos!=t||t>=end[peer])continue;
   auto T=table(f),V=table(peer);
   for(int v=0;v<K;v++){Bits d=support(f,v,T),e=support(peer,v,V);
    for(int a=0;a<A;a++)if((d&(Bits(1)<<T[a]))&&(e&(Bits(1)<<V[a])))score[v]++;
   }
  }
  stable_sort(order.begin(),order.end(),[&](int a,int b){return score[a]>score[b];});return order;
 }
'''
 pos=s.index(' bool dfs(int depth)');s=s[:pos]+order+s[pos:]
 s=s.replace('Saved old=s[b];for(int v=0;v<K;v++){Mark m=mark();if(push(b,v)', 'Saved old=s[b];for(int v:action_order(b)){Mark m=mark();if(push(b,v)')
 s=s.replace('auto data=rows(in),crib=rows(in);','e.anchors=rv(in);auto data=rows(in),crib=rows(in);')
 s=s.replace('if(!propagate())return false;advance(f,v);return join(f);','advance(f,v);if(!join(f))return false;return propagate();')
 s=s.replace('if((++nodes&1023)==0)check();','++nodes;check();')
 s=s.replace('e.hybrid;e.prior=rv(in);','e.hybrid>>e.phaseOff>>e.overA;e.prior=rv(in);')
 # JSON statistics for the last completed consistent support scan.
 pos=s.index(' out<<",\\\"join_checks')
 s=s[:pos]+r''' out<<",\"phase_calls\":"<<e.phaseCalls<<",\"phase_cells\":"<<e.phaseCells<<",\"phase_rounds\":"<<e.phaseRounds<<",\"phase_seconds\":"<<e.phaseSeconds<<",\"singleton_cells\":"<<e.lastSingleton<<",\"max_singleton_cells\":"<<e.maxSingleton<<",\"root_singleton_cells\":"<<e.rootSingleton;
'''+s[pos:]
 return s
if __name__=='__main__':
 p=ROOT/'scripts/pp1191_solver.cpp';p.write_text(source());os.execv('/usr/bin/clang++',['clang++','-O3','-std=c++17',str(p),'-o',str(G/'pp1191_solver')])
