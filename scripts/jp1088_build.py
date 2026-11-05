"""Produce the task-owned native fork; never modifies the 965 source."""
from jp1088_common import *
def main():
    src=(ROOT/'scripts/kprt965_diagnostic_v2.cpp').read_text()
    src=src.replace('// Independent known-plaintext I_ARC solver. No historical solver code/imports.',
       '// Step1088 puzzle solver, derived from the preserved independent965 snapshot.\n'
       '// New: passage transport + bidirectional bijection folding, joint origin-rank DP,\n'
       '// exact three-pair side matching support, and affine-deck table propagation.')
    src=src.replace('int head=0,V,MO,RX,RY,bankTask,matchTask,origin=0;',
       'int head=0,V,MO,RX,RY,bankTask,matchTask,origin=0,physicalOrigin=0;\n'
       ' bool affine=false; int maxDepth=0,rootOpenLabels=0,rootOpenActions=0,rootOpenReaders=0;\n'
       ' int deepestOpenLabels=0,deepestOpenActions=0,deepestOpenReaders=0;\n'
       ' uint64_t rawNodes=0,rawEdges=0,transportJoins=0,foldJoins=0,foldPasses=0,matchingExactCalls=0;\n'
       ' vector<array<int,5>> passages,softPassages; vector<char> everFixed;\n'
       ' array<int,27> softPriority{}; int softPriorityUses=0;')
    a=src.index(' bool bank(){');b=src.index(' bool countside(',a)
    src=src[:a]+''' bool bank(){
   bankCalls++;array<Mask,27> support{};Mask xx=0,yy=0;
   Mask rx=dom[RX],ry=dom[RY];bool any=false;
   // Sum over every cyclic reader rank within this ONE physical origin cube.
   // No rank gets a censored share of the timer, and no physical cube changes.
   for(int o=0;o<27;o++)for(int fst=0;fst<2;fst++){
     array<Mask,27> bd;for(int k=0;k<27;k++)bd[k]=dom[B[(k-o+27)%27]];
     bool f[84][28][2]={},g[84][28][2]={};f[0][0][0]=1;
     auto skip=[&](int p,int k){return !(rx&bit(p))&&(!(ry&bit(p))||p-k<13);};
     auto take=[&](int p,int k,int prev){return k<27&&!prev&&(bd[k]&bit(p))&&!(ry&bit(p))&&(!(rx&bit(p))||k<14);};
     for(int p=0;p<83;p++)for(int k=0;k<=27;k++)for(int pr=0;pr<2;pr++)if(f[p][k][pr]){
       if((p||!fst)&&skip(p,k))f[p+1][k][0]=1;
       if((p||fst)&&take(p,k,pr))f[p+1][k+1][1]=1;
     }
     for(int pr=0;pr<2;pr++)g[83][27][pr]=!(pr&&fst);
     for(int p=82;p>=0;p--)for(int k=0;k<=27;k++)for(int pr=0;pr<2;pr++)
       g[p][k][pr]=((p||!fst)&&skip(p,k)&&g[p+1][k][0])||((p||fst)&&take(p,k,pr)&&g[p+1][k+1][1]);
     if(!g[0][0][0])continue;any=true;
     for(int p=0;p<83;p++)for(int k=0;k<=27;k++)for(int pr=0;pr<2;pr++)if(f[p][k][pr]){
       if((p||!fst)&&skip(p,k)&&g[p+1][k][0]&&p-k<13)yy|=bit(p);
       if((p||fst)&&take(p,k,pr)&&g[p+1][k+1][1]){support[(k-o+27)%27]|=bit(p);if(k<14)xx|=bit(p);}
     }
   }
   if(!any)return false;
   for(int j=0;j<27;j++)if(!narrow(B[j],support[j]))return false;
   bool changed=xx!=xp||yy!=yp;xp=xx;yp=yy;
   if(changed)for(int a=0;a<27;a++)enqueue(edges.size()+a);
   Mask needX=rx,needY=ry;
   for(int a=0;a<27;a++)for(int p=0;p<83;p++){
     Mask d=dom[mid(a,p)];if(pop(d)!=1||d==bit(p))continue;int r=first(d);
     bool x=(xp&bit(p))&&(xp&bit(r)),y=(yp&bit(p))&&(yp&bit(r));
     if(!x&&!y)return false;
     if(x&&!y)needX|=bit(p)|bit(r);if(y&&!x)needY|=bit(p)|bit(r);
   }
   if(needX&needY)return false;
   if(needX!=rx){trail.push_back({RX,dom[RX]});dom[RX]=needX;enqueue(bankTask);}
   if(needY!=ry){trail.push_back({RY,dom[RY]});dom[RY]=needY;enqueue(bankTask);}
   return true;
 }
 bool exactside(int a,Mask side){
   matchingExactCalls++;vector<int> sites;while(side){int p=first(side);side&=side-1;sites.push_back(p);}
   int m=sites.size(),full=(1<<m)-1;vector<int> allowed(m),supported(m);
   for(int i=0;i<m;i++)for(int j=0;j<m;j++)if(dom[mid(a,sites[i])]&bit(sites[j]))allowed[i]|=1<<j;
   vector<int8_t> memo((1<<m)*4,-1),seen((1<<m)*4,0);
   function<bool(int,int)> feasible=[&](int mask,int pairs)->bool{
     if(pairs<0||__builtin_popcount((unsigned)mask)<2*pairs)return false;
     if(!mask)return pairs==0;
     int ix=mask*4+pairs;if(memo[ix]>=0)return memo[ix];
     int i=__builtin_ctz((unsigned)mask),rest=mask&~(1<<i);bool ok=false;
     if((allowed[i]&(1<<i))&&feasible(rest,pairs))ok=true;
     int opts=rest&allowed[i];while(opts&&!ok){int j=__builtin_ctz((unsigned)opts);opts&=opts-1;
       if((allowed[j]&(1<<i))&&feasible(rest&~(1<<j),pairs-1))ok=true;}
     memo[ix]=ok;return ok;
   };
   if(!feasible(full,3))return false;
   function<void(int,int)> visit=[&](int mask,int pairs){
     if(!mask)return;int ix=mask*4+pairs;if(seen[ix])return;seen[ix]=1;
     int i=__builtin_ctz((unsigned)mask),rest=mask&~(1<<i);
     if((allowed[i]&(1<<i))&&feasible(rest,pairs)){supported[i]|=1<<i;visit(rest,pairs);}
     int opts=rest&allowed[i];while(opts){int j=__builtin_ctz((unsigned)opts);opts&=opts-1;
       if((allowed[j]&(1<<i))&&feasible(rest&~(1<<j),pairs-1)){
         supported[i]|=1<<j;supported[j]|=1<<i;visit(rest&~(1<<j),pairs-1);}}
   };visit(full,3);
   for(int i=0;i<m;i++){Mask keep=0;for(int j=0;j<m;j++)if(supported[i]&(1<<j))keep|=bit(sites[j]);
     if(!narrow(mid(a,sites[i]),keep))return false;}
   return true;
 }
 bool affinetable(bool save=false){
   array<Mask,83> support{};bool any=false;
   for(int a=1;a<83;a++)for(int b=0;b<83;b++){
     bool ok=true;for(int c=0;c<83;c++)if(!(dom[I[c]]&bit((a*c+b)%83))){ok=false;break;}
     if(!ok)continue;any=true;
     if(save){for(int c=0;c<83;c++)labelAt[(a*c+b)%83]=c;return true;}
     for(int c=0;c<83;c++)support[c]|=bit((a*c+b)%83);
   }
   if(!any)return false;
   for(int c=0;c<83;c++)if(!narrow(I[c],support[c]))return false;
   return true;
 }
''' + src[b:]
    src=src.replace('if(pop(xp)==14&&pop(yp)==13){if(!countside(a,xp,6)||!countside(a,yp,6))return false;}',
        'if(pop(xp)==14&&pop(yp)==13){if(!exactside(a,xp)||!exactside(a,yp))return false;}')
    src=src.replace('matchCalls++;array<int,83> at;at.fill(-1);',
        'matchCalls++;if(affine)return affinetable(save);array<int,83> at;at.fill(-1);')
    src=src.replace('if(!propagate())return false;\n   int choice=-1,best=1000000;',
       '''if(!propagate())return false;
   int ol=0,oa=0,orr=0;
   for(int c=0;c<83;c++)ol+=pop(dom[I[c]])>1;
   for(int j=0;j<27;j++)orr+=pop(dom[B[j]])>1;
   for(int i=0;i<27*83;i++){oa+=pop(dom[MO+i])>1;if(pop(dom[MO+i])==1)everFixed[i]=1;}
   if(depth==0){rootOpenLabels=ol;rootOpenActions=oa;rootOpenReaders=orr;}
   if(depth>=maxDepth){maxDepth=depth;deepestOpenLabels=ol;deepestOpenActions=oa;deepestOpenReaders=orr;}
   int choice=-1,best=1000000;''')
    a=src.index(' void build(){');b=src.index(' void run(){',a)
    src=src[:a]+''' void build(){
   DSU ds;for(int i=0;i<110;i++)ds.add();vector<Edge> raw;
   vector<vector<vector<int>>> path(pt.size(),vector<vector<int>>(83));
   for(int b=0;b<(int)pt.size();b++){
     array<int,83> last;last.fill(-1);for(int t=0;t<(int)ct[b].size();t++)last[ct[b][t]]=t;
     for(int c=0;c<83;c++)if(last[c]>=0){
       int prev=27+c;
       for(int t=0;t<=last[c];t++){
         int cur=t?ds.add():prev;path[b][c].push_back(cur);
         if(t)raw.push_back({prev,cur,t-1>=3?pt[b][t-4]:-1});
         if(ct[b][t]==c){int j=pt[b][t];for(int u=max(0,t-3);u<t;u++)j+=pt[b][u]+1;ds.join(cur,j%27);}
         prev=cur;
       }
     }
   }
   rawNodes=ds.p.size();rawEdges=raw.size();
   // Each passage carries a fixed OUTPUT relabelling, not a permutation of
   // physical coordinates. Equal supplied source/context implies that mapped
   // cards occupy equal physical sites at the entering deck states.
   for(auto h:passages){int i=h[0],j=h[1],s=h[2],t=h[3],n=h[4];bool same=s>=3&&t>=3;
     for(int d=-3;d<n&&same;d++)if(pt[i][s+d]!=pt[j][t+d])same=false;
     if(!same)continue;array<int,83> map,rev;map.fill(-1);rev.fill(-1);bool iso=true;
     for(int d=0;d<n;d++){int c=ct[i][s+d],v=ct[j][t+d];
       if((map[c]>=0&&map[c]!=v)||(rev[v]>=0&&rev[v]!=c)){iso=false;break;}map[c]=v;rev[v]=c;}
     if(!iso)continue;
     for(int c=0;c<83;c++)if(map[c]>=0){int x=path[i][c][s],y=path[j][map[c]][t];
       if(ds.root(x)!=ds.root(y)){ds.join(x,y);transportJoins++;}}
   }
   // Congruence closure in BOTH directions is valid because every transition
   // is a bijection. This propagates transported equalities across action words
   // before any action endpoint is guessed.
   while(true){foldPasses++;uint64_t joins=0;map<pair<int,int>,int> forward,backward;
     for(auto e:raw){int u=ds.root(e.u),v=ds.root(e.v);auto k=make_pair(e.a,u);
       auto f=forward.find(k);if(f==forward.end())forward[k]=v;
       else if(ds.root(f->second)!=ds.root(v)){ds.join(f->second,v);joins++;}
       u=ds.root(e.u);v=ds.root(e.v);k=make_pair(e.a,v);
       auto g=backward.find(k);if(g==backward.end())backward[k]=u;
       else if(ds.root(g->second)!=ds.root(u)){ds.join(g->second,u);joins++;}
     }foldJoins+=joins;if(!joins)break;
   }
   vector<int> idx(ds.p.size(),-1);V=0;
   for(int i=0;i<(int)idx.size();i++)if(ds.root(i)==i)idx[i]=V++;
   for(int i=0;i<(int)idx.size();i++)idx[i]=idx[ds.root(i)];
   for(int j=0;j<27;j++)B[j]=idx[j];for(int c=0;c<83;c++)I[c]=idx[27+c];
   set<array<int,3>> seen;
   for(auto e:raw)if(seen.insert({idx[e.u],idx[e.v],e.a}).second)edges.push_back({idx[e.u],idx[e.v],e.a});
   adj.resize(V);for(int e=0;e<(int)edges.size();e++){auto z=edges[e];adj[z.u].push_back(e);adj[z.v].push_back(e);if(z.a>=0)byletter[z.a].push_back(e);}
   MO=V;RX=MO+27*83;RY=RX+1;bankTask=edges.size()+27;matchTask=bankTask+1;
   queued.resize(matchTask+1);everFixed.resize(27*83);
 }
''' + src[b:]
    a=src.index(' void run(){');b=src.index(' void output(',a)
    src=src[:a]+''' void run(){
   start=chrono::steady_clock::now();build();cubeDeadline=cap;cubes=1;
   dom.assign(RY+1,ALL);dom[RX]=dom[RY]=0;trail.clear();q.clear();head=0;fill(queued.begin(),queued.end(),0);xp=yp=ALL;
   bool ok=true;
   for(int j=0;j<27;j++)if(fixedB[j]>=0)ok=ok&&narrow(B[j],bit(fixedB[j]));
   ok=ok&&narrow(B[0],bit(physicalOrigin));
   for(int c=0;c<83;c++)if(fixedI[c]>=0)ok=ok&&narrow(I[c],bit(fixedI[c]));
   for(int a=0;a<27;a++)for(int p=0;p<83;p++){
     Mask d=bit(p);if(p<=56)for(int r=0;r<=56;r++)d|=bit(r);
     if(fixedM[a*83+p]>=0)d&=bit(fixedM[a*83+p]);ok=ok&&narrow(mid(a,p),d);
   }
   enqueue(bankTask);enqueue(matchTask);for(int a=0;a<27;a++)enqueue(edges.size()+a);for(int e=0;e<(int)edges.size();e++)enqueue(e);
   if(ok&&dfs())solved=true;
   if(cubeTimedout)cubesCapped=1;
 }
''' + src[b:]
    src=src.replace('#include <numeric>','#include <numeric>\n#include <map>')
    src=src.replace('int score=n*100-min(uses[a*83+p],99);',
                    'int score=n*100-min(uses[a*83+p]+softPriority[a],99);')
    src=src.replace('s.seed>>nb;', 's.seed>>nb>>s.physicalOrigin>>s.affine;')
    src=src.replace('if(!in)return 3;s.stopfile=',
       'int np;in>>np;for(int i=0;i<np;i++){array<int,5> h;for(int&v:h)in>>v;s.passages.push_back(h);}\n'
       ' int ns;in>>ns;for(int i=0;i<ns;i++){array<int,5> h;for(int&v:h)in>>v;s.softPassages.push_back(h);\n'
       '  for(int d=0;d<h[4];d++){s.softPriority[s.pt[h[0]][h[2]+d]]++;s.softPriority[s.pt[h[1]][h[3]+d]]++;s.softPriorityUses+=2;}}\n'
       ' if(!in)return 3;s.stopfile=')
    src=src.replace('if(solved){f<<',
       '''f<<",\\"raw_nodes\\":"<<rawNodes<<",\\"raw_edges\\":"<<rawEdges
     <<",\\"transport_joins\\":"<<transportJoins<<",\\"fold_joins\\":"<<foldJoins<<",\\"fold_passes\\":"<<foldPasses
     <<",\\"exact_matching_calls\\":"<<matchingExactCalls<<",\\"max_depth\\":"<<maxDepth
     <<",\\"root_open_labels\\":"<<rootOpenLabels<<",\\"root_open_actions\\":"<<rootOpenActions<<",\\"root_open_readers\\":"<<rootOpenReaders
     <<",\\"deepest_open_labels\\":"<<deepestOpenLabels<<",\\"deepest_open_actions\\":"<<deepestOpenActions<<",\\"deepest_open_readers\\":"<<deepestOpenReaders;
   int never=0;for(char v:everFixed)never+=!v;f<<",\\"action_images_never_fixed\\":"<<never<<",\\"soft_priority_uses\\":"<<softPriorityUses;
   if(solved){f<<''')
    dst=ROOT/'scripts/jp1088_solver.cpp';dst.write_text(src)
    cmd=['clang++','-O2','-std=c++17',str(dst),'-o',str(G/'solver')]
    subprocess.run(cmd,check=True)
    write(R/'BUILD1088.json',dict(source=pin(dst),binary=pin(G/'solver'),command=cmd,
          base=pin(ROOT/'scripts/kprt965_diagnostic_v2.cpp'),generator=pin(Path(__file__))))
if __name__=='__main__':main()
