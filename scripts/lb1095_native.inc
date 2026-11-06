 // Native plaintext variables share one domain across every aligned copy.
 int ns=83,na=27,pairs=3,xcount=14,ycount=13;
 Mask full=ALL,letters=(Mask(1)<<27)-1;
 int CO,obsTask,guardTask,neqTask; bool initialValid=true,enumerateAll=false;
 vector<vector<int>> cls;vector<Mask> classInitial;
 struct Obs{int node;vector<pair<int,int>> terms;int constant;};
 struct Guard{vector<pair<int,int>> eq;vector<pair<int,int>> positions;};
 vector<Obs> observations;vector<Guard> guards;vector<pair<int,int>> unequal;
 vector<vector<int>> classWatch,nodeWatch;
 vector<vector<int>> answerPlain;set<vector<int>> solutions;
 uint64_t latentBranches=0,latentEdgeCalls=0,observationCalls=0,guardCalls=0,guardActive=0;
 int rootOpenLatent=0,deepestOpenLatent=0,minOpenLatent=1000000;
 Mask Down(Mask v){return (v>>1)|((v&1)<<(ns-1));}
 Mask Up(Mask v){return ((v<<1)&full)|(v>>(ns-1));}
 Mask rotateLetters(Mask v,int shift){shift%=na;return shift?((v<<shift)|(v>>(na-shift)))&letters:v;}
 Mask sums(Mask x,Mask y){Mask z=0;while(x){int p=first(x);x&=x-1;z|=rotateLetters(y,p);}return z;}
 Mask multiplied(Mask x,int k){Mask z=0;while(x){int p=first(x);x&=x-1;z|=bit((p*k)%na);}return z;}
 bool smallbank(){
   bankCalls++;array<Mask,27> support{};Mask xx=0,yy=0;bool any=false;
   for(int p=0;p<ns;p++)for(int q=0;q<ns;q++){
     if(p==q||(p+1)%ns==q||(q+1)%ns==p)continue;
     int rr[2]={p,q};if(!(dom[B[0]]&bit(p))||!(dom[B[1]]&bit(q)))continue;
     Mask x=bit(p)|bit(q),y=full&~x;
     if((dom[RX]&~x)||(dom[RY]&~y)||(x&~dom[AX])||(y&~dom[AY]))continue;
     any=true;support[0]|=bit(p);support[1]|=bit(q);xx|=x;yy|=y;
   }
   if(!any)return false;for(int j=0;j<na;j++)if(!narrow(B[j],support[j]))return false;
   bool changed=xx!=xp||yy!=yp;xp=xx;yp=yy;
   if(changed)for(int a=0;a<na;a++)enqueue(edges.size()+a);
   return true;
 }
 bool observation(int oi){
   observationCalls++;auto &o=observations[oi];int m=o.terms.size();
   vector<Mask> pref(m+1),suff(m+1);pref[0]=bit(o.constant%na);suff[m]=1;
   for(int i=0;i<m;i++)pref[i+1]=sums(pref[i],multiplied(dom[CO+o.terms[i].first],o.terms[i].second));
   for(int i=m-1;i>=0;i--)suff[i]=sums(multiplied(dom[CO+o.terms[i].first],o.terms[i].second),suff[i+1]);
   Mask indices=0,sites=0;
   for(int j=0;j<na;j++)if((pref[m]&bit(j))&&(dom[o.node]&dom[B[j]])){indices|=bit(j);sites|=dom[B[j]];}
   if(!indices||!narrow(o.node,sites))return false;
   if(pop(indices)==1&&!narrow(B[first(indices)],dom[o.node]))return false;
   for(int i=0;i<m;i++){
     Mask other=sums(pref[i],suff[i+1]),keep=0,d=dom[CO+o.terms[i].first];
     while(d){int v=first(d);d&=d-1;if(rotateLetters(other,v*o.terms[i].second)&indices)keep|=bit(v);}
     if(!narrow(CO+o.terms[i].first,keep))return false;
   }return true;
 }
 bool guard(int gi){
   guardCalls++;auto &g=guards[gi];bool active=true;vector<pair<int,int>> uncertain;
   for(auto [c,d]:g.eq){Mask x=dom[CO+c],y=dom[CO+d];if(!(x&y))return true;
     if(c!=d&&!(pop(x)==1&&x==y)){active=false;uncertain.push_back({c,d});}}
   if(active){guardActive++;for(auto [u,v]:g.positions){Mask both=dom[u]&dom[v];if(!narrow(u,both)||!narrow(v,both))return false;}return true;}
   bool impossible=false;for(auto [u,v]:g.positions)if(!(dom[u]&dom[v]))impossible=true;
   if(impossible&&uncertain.size()==1){auto [c,d]=uncertain[0];
     if(pop(dom[CO+c])==1&&!narrow(CO+d,~dom[CO+c]))return false;
     if(pop(dom[CO+d])==1&&!narrow(CO+c,~dom[CO+d]))return false;
   }return true;
 }
 bool inequality(int k){auto [c,d]=unequal[k];if(c==d)return false;
   if(pop(dom[CO+c])==1&&!narrow(CO+d,~dom[CO+c]))return false;
   if(pop(dom[CO+d])==1&&!narrow(CO+c,~dom[CO+d]))return false;return true;}
 bool latentedge(int e){
   latentEdgeCalls++;auto z=edges[e];int c=-2-z.a;Mask ls=dom[CO+c],src=Down(dom[z.u]),dst=dom[z.v],forward=0,backward=0,keep=0;
   while(ls){int a=first(ls);ls&=ls-1;Mask out=image(a,src);if(out&dst){keep|=bit(a);forward|=out;backward|=image(a,dst);}}
   if(!narrow(CO+c,keep)||!narrow(z.v,forward)||!narrow(z.u,Up(backward)))return false;
   if(pop(dom[CO+c])==1){int a=first(dom[CO+c]);src=Down(dom[z.u]);dst=dom[z.v];
     if(pop(src)==1&&!narrow(mid(a,first(src)),dst))return false;
     if(pop(dst)==1&&!narrow(mid(a,first(dst)),src))return false;}
   return true;
 }
 void buildlatent(){
   // Input classes already contain mandatory tree/passage and shared-cipher-prefix equalities.
   DSU ds;for(int i=0;i<na+ns;i++)ds.add();vector<Edge> raw;
   vector<vector<vector<int>>> path(pt.size(),vector<vector<int>>(ns));vector<pair<int,int>> observeAt;
   for(int b=0;b<(int)pt.size();b++){
     array<int,83> last;last.fill(-1);for(int t=0;t<(int)ct[b].size();t++)last[ct[b][t]]=t;
     for(int c=0;c<ns;c++)if(last[c]>=0){int prev=na+c;
       for(int t=0;t<=last[c];t++){
         int cur=t?ds.add():prev;path[b][c].push_back(cur);
         if(t){int driver=t>=4?cls[b][t-4]:-1;
           int action=driver<0?-1:pop(classInitial[driver])==1?first(classInitial[driver]):-2-driver;
           raw.push_back({prev,cur,action});}
         if(ct[b][t]==c){map<int,int> terms;int constant=min(t,3);
           for(int u=max(0,t-3);u<=t;u++)terms[cls[b][u]]++;
           Obs o;o.node=cur;o.constant=constant;for(auto term:terms)o.terms.push_back(term);
           bool fixed=true;int j=constant;for(auto [k,m]:o.terms){if(pop(classInitial[k])!=1)fixed=false;else j+=m*first(classInitial[k]);}
           if(fixed)ds.join(cur,j%na);else observations.push_back(o);
         }prev=cur;
       }
     }
   }
   rawNodes=ds.p.size();rawEdges=raw.size();
   for(auto h:passages){int i=h[0],j=h[1],s=h[2],t=h[3],len=h[4];if(s<3||t<3)continue;
     array<int,83> mp,rev;mp.fill(-1);rev.fill(-1);bool iso=true;
     for(int d=0;d<len;d++){int c=ct[i][s+d],v=ct[j][t+d];if((mp[c]>=0&&mp[c]!=v)||(rev[v]>=0&&rev[v]!=c)){iso=false;break;}mp[c]=v;rev[v]=c;}
     if(!iso)continue;Guard g;bool active=true,impossible=false;set<pair<int,int>> uniq;
     for(int d=-3;d<len;d++){int c=cls[i][s+d],v=cls[j][t+d];if(c==v)continue;if(c>v)swap(c,v);
       if(!(classInitial[c]&classInitial[v]))impossible=true;
       if(pop(classInitial[c])==1&&classInitial[c]==classInitial[v])continue;
       active=false;uniq.insert({c,v});}
     if(impossible)continue;g.eq.assign(uniq.begin(),uniq.end());
     for(int c=0;c<ns;c++)if(mp[c]>=0){int u=path[i][c][s],v=path[j][mp[c]][t];
       if(active){if(ds.root(u)!=ds.root(v)){ds.join(u,v);transportJoins++;}}
       else g.positions.push_back({u,v});}
     if(!active)guards.push_back(g);
   }
   while(true){foldPasses++;uint64_t joins=0;map<pair<int,int>,int> forward,backward;
     for(auto e:raw){int u=ds.root(e.u),v=ds.root(e.v);auto k=make_pair(e.a,u);auto f=forward.find(k);
       if(f==forward.end())forward[k]=v;else if(ds.root(f->second)!=ds.root(v)){ds.join(f->second,v);joins++;}
       u=ds.root(e.u);v=ds.root(e.v);k=make_pair(e.a,v);auto g=backward.find(k);
       if(g==backward.end())backward[k]=u;else if(ds.root(g->second)!=ds.root(u)){ds.join(g->second,u);joins++;}}
     foldJoins+=joins;if(!joins)break;
   }
   vector<int> idx(ds.p.size(),-1);V=0;for(int i=0;i<(int)idx.size();i++)if(ds.root(i)==i)idx[i]=V++;
   for(int i=0;i<(int)idx.size();i++)idx[i]=idx[ds.root(i)];
   for(int j=0;j<na;j++)B[j]=idx[j];for(int c=0;c<ns;c++)I[c]=idx[na+c];
   set<array<int,3>> seen;for(auto e:raw)if(seen.insert({idx[e.u],idx[e.v],e.a}).second)edges.push_back({idx[e.u],idx[e.v],e.a});
   MO=V;RX=MO+na*ns;RY=RX+1;AX=RY+1;AY=AX+1;CO=AY+1;
   bankTask=edges.size()+na;matchTask=bankTask+1;obsTask=matchTask+1;guardTask=obsTask+observations.size();neqTask=guardTask+guards.size();
   queued.resize(neqTask+unequal.size());everFixed.resize(na*ns);adj.resize(V);nodeWatch.resize(V);classWatch.resize(classInitial.size());
   for(int e=0;e<(int)edges.size();e++){auto z=edges[e];adj[z.u].push_back(e);adj[z.v].push_back(e);
     if(z.a>=0)byletter[z.a].push_back(e);else if(z.a< -1){classWatch[-2-z.a].push_back(e);for(int a=0;a<na;a++)byletter[a].push_back(e);}}
   for(int i=0;i<(int)observations.size();i++){auto &o=observations[i];o.node=idx[o.node];nodeWatch[o.node].push_back(obsTask+i);
     for(int j=0;j<na;j++)nodeWatch[B[j]].push_back(obsTask+i);for(auto [c,m]:o.terms)classWatch[c].push_back(obsTask+i);}
   for(int i=0;i<(int)guards.size();i++){auto &g=guards[i];for(auto &[u,v]:g.positions){u=idx[u];v=idx[v];nodeWatch[u].push_back(guardTask+i);nodeWatch[v].push_back(guardTask+i);}
     for(auto [c,d]:g.eq){classWatch[c].push_back(guardTask+i);classWatch[d].push_back(guardTask+i);}}
   for(int i=0;i<(int)unequal.size();i++){auto [c,d]=unequal[i];classWatch[c].push_back(neqTask+i);classWatch[d].push_back(neqTask+i);}
 }
