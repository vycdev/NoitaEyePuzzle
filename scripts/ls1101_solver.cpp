#define main lb1095_full_main
#include "ls1101_full.cpp"
#undef main
struct LatentSolver{
 double cap;uint32_t seed;chrono::steady_clock::time_point start;
 vector<vector<int>> pt,ct;vector<int> fixedI,fixedB,fixedM;
 vector<Edge> edges;vector<vector<int>> adj;array<vector<int>,27> byletter;
 vector<Mask> dom;vector<Change> trail;vector<int> q;vector<char> queued;
 int head=0,V,MO,RX,RY,AX,AY,bankTask,matchTask,origin=0,physicalOrigin=0;
 uint64_t namingBranches=0,bankBranches=0,readerBranches=0,actionBranches=0;
 int rootOpenBank=0,deepestOpenBank=0,firstExactDepth=-1,currentDepth=0;
 bool affine=false; int maxDepth=0,rootOpenLabels=0,rootOpenActions=0,rootOpenReaders=0;
 int deepestOpenLabels=0,deepestOpenActions=0,deepestOpenReaders=0;
 uint64_t rawNodes=0,rawEdges=0,transportJoins=0,foldJoins=0,foldPasses=0,matchingExactCalls=0;
 vector<array<int,5>> passages,softPassages; vector<char> everFixed;
 array<int,27> softPriority{}; int softPriorityUses=0;
 array<int,27>B;array<int,83>I;array<int,83> labelAt;array<array<int,83>,27> answerM;
 array<int,27> answerB;array<int,83> answerD;Mask xp=ALL,yp=ALL;
 uint64_t nodes=0,edgeCalls=0,bankCalls=0,actionCalls=0,matchCalls=0,cuts=0,conflicts=0,leaves=0;
 int cubes=0,cubesCapped=0;bool timedout=false,solved=false,cubeTimedout=false,hardStop=false;
 double nextProgress=30,cubeDeadline=1e100,nextStopCheck=0;string stopfile;
 double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
 bool clockok(){
   double t=elapsed();
   if(t>=nextStopCheck){nextStopCheck=t+1;ifstream stop(stopfile);if(stop.good())hardStop=true;}
   if(t>=cap||hardStop){hardStop=true;timedout=cubeTimedout=true;return false;}
   if(t>=cubeDeadline){timedout=cubeTimedout=true;return false;}return true;
 }
 int mid(int a,int p){return MO+a*ns+p;}
 void enqueue(int x){if(!queued[x]){queued[x]=1;q.push_back(x);}}
 bool narrow(int id,Mask mask){
   Mask v=dom[id]&mask;if(!v)return false;if(v==dom[id])return true;
   trail.push_back({id,dom[id]});cuts+=pop(dom[id])-pop(v);dom[id]=v;
   if(id<V){for(int e:adj[id])enqueue(e);for(int task:nodeWatch[id])enqueue(task);
     for(int j=0;j<na;j++)if(B[j]==id){enqueue(bankTask);break;}
     for(int c=0;c<ns;c++)if(I[c]==id){enqueue(matchTask);break;}
   }else if(id<MO+na*ns){int a=(id-MO)/ns;enqueue(edges.size()+a);enqueue(bankTask);
     for(int e:byletter[a])enqueue(e);
   }else if(id>=CO){for(int task:classWatch[id-CO])enqueue(task);}
   else enqueue(bankTask);
   return true;
 }
 void undo(size_t n){while(trail.size()>n){auto t=trail.back();trail.pop_back();dom[t.id]=t.old;}
   q.clear();head=0;fill(queued.begin(),queued.end(),0);xp=yp=ALL;
   // Role masks are recomputed before any subsequent action propagation.
   enqueue(bankTask);
 }
 Mask image(int a,Mask s){if(a<0)return s;
   Mask out=0;while(s){int p=first(s);s&=s-1;out|=dom[mid(a,p)];if(out==ALL)break;}return out;
 }
 bool edge(int e){
   edgeCalls++;auto z=edges[e];Mask src=Down(dom[z.u]),dst=dom[z.v];
   if(!narrow(z.v,image(z.a,src)))return false;
   if(!narrow(z.u,Up(image(z.a,dom[z.v]))))return false;
   if(z.a>=0){src=Down(dom[z.u]);dst=dom[z.v];
     if(pop(src)==1&&!narrow(mid(z.a,first(src)),dst))return false;
     if(pop(dst)==1&&!narrow(mid(z.a,first(dst)),src))return false;
   }
   return true;
 }
 // Exactly enumerate independent cyclic banks compatible with current sorted
 // reader domains and forced X/Y roles. Forward/backward DP retains every
 // supported reader value; it also exports possible X and Y sites.
 bool bank(){
   if(ns==5)return smallbank();
   bankCalls++;array<Mask,27> support{};Mask xx=0,yy=0;
   Mask rx=dom[RX],ry=dom[RY];bool any=false;
   // Sum over every cyclic reader rank within this ONE physical origin cube.
   // No rank gets a censored share of the timer, and no physical cube changes.
   for(int o=0;o<na;o++)for(int fst=0;fst<2;fst++){
     array<Mask,27> bd;for(int k=0;k<na;k++)bd[k]=dom[B[(k-o+na)%na]];
     bool f[84][28][2]={},g[84][28][2]={};f[0][0][0]=1;
     auto skip=[&](int p,int k){return !(rx&bit(p))&&(!(ry&bit(p))||p-k<13)&&(!(p-k<13)||bool(dom[AY]&bit(p)));};
     auto take=[&](int p,int k,int prev){return k<na&&!prev&&(bd[k]&bit(p))&&!(ry&bit(p))&&(!(rx&bit(p))||k<14)&&(k>=14||bool(dom[AX]&bit(p)));};
     for(int p=0;p<ns;p++)for(int k=0;k<=na;k++)for(int pr=0;pr<2;pr++)if(f[p][k][pr]){
       if((p||!fst)&&skip(p,k))f[p+1][k][0]=1;
       if((p||fst)&&take(p,k,pr))f[p+1][k+1][1]=1;
     }
     for(int pr=0;pr<2;pr++)g[ns][na][pr]=!(pr&&fst);
     for(int p=82;p>=0;p--)for(int k=0;k<=na;k++)for(int pr=0;pr<2;pr++)
       g[p][k][pr]=((p||!fst)&&skip(p,k)&&g[p+1][k][0])||((p||fst)&&take(p,k,pr)&&g[p+1][k+1][1]);
     if(!g[0][0][0])continue;any=true;
     for(int p=0;p<ns;p++)for(int k=0;k<=na;k++)for(int pr=0;pr<2;pr++)if(f[p][k][pr]){
       if((p||!fst)&&skip(p,k)&&g[p+1][k][0]&&p-k<13)yy|=bit(p);
       if((p||fst)&&take(p,k,pr)&&g[p+1][k+1][1]){support[(k-o+na)%na]|=bit(p);if(k<14)xx|=bit(p);}
     }
   }
   if(!any)return false;
   for(int j=0;j<na;j++)if(!narrow(B[j],support[j]))return false;
   bool changed=xx!=xp||yy!=yp;xp=xx;yp=yy;
   if(changed)for(int a=0;a<na;a++)enqueue(edges.size()+a);
   Mask needX=rx,needY=ry;
   for(int a=0;a<na;a++)for(int p=0;p<ns;p++){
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
   if(!feasible(full,pairs))return false;
   function<void(int,int)> visit=[&](int mask,int pairs){
     if(!mask)return;int ix=mask*4+pairs;if(seen[ix])return;seen[ix]=1;
     int i=__builtin_ctz((unsigned)mask),rest=mask&~(1<<i);
     if((allowed[i]&(1<<i))&&feasible(rest,pairs)){supported[i]|=1<<i;visit(rest,pairs);}
     int opts=rest&allowed[i];while(opts){int j=__builtin_ctz((unsigned)opts);opts&=opts-1;
       if((allowed[j]&(1<<i))&&feasible(rest&~(1<<j),pairs-1)){
         supported[i]|=1<<j;supported[j]|=1<<i;visit(rest&~(1<<j),pairs-1);}}
   };visit(full,pairs);
   for(int i=0;i<m;i++){Mask keep=0;for(int j=0;j<m;j++)if(supported[i]&(1<<j))keep|=bit(sites[j]);
     if(!narrow(mid(a,sites[i]),keep))return false;}
   return true;
 }
 bool affinetable(bool save=false){
   array<Mask,83> support{};bool any=false;
   for(int a=1;a<ns;a++)for(int b=0;b<ns;b++){
     bool ok=true;for(int c=0;c<ns;c++)if(!(dom[I[c]]&bit((a*c+b)%ns))){ok=false;break;}
     if(!ok)continue;any=true;
     if(save){for(int c=0;c<ns;c++)labelAt[(a*c+b)%ns]=c;return true;}
     for(int c=0;c<ns;c++)support[c]|=bit((a*c+b)%ns);
   }
   if(!any)return false;
   for(int c=0;c<ns;c++)if(!narrow(I[c],support[c]))return false;
   return true;
 }
 bool countside(int a,Mask side,int required){
   int forced=0,possible=0;Mask s=side;
   while(s){int p=first(s);s&=s-1;Mask d=dom[mid(a,p)];forced+=!(d&bit(p));possible+=bool(d&~bit(p));}
   if(forced>required||possible<required)return false;
   s=side;while(s){int p=first(s);s&=s-1;Mask d=dom[mid(a,p)];
     if(forced==required&&(d&bit(p))&&!narrow(mid(a,p),bit(p)))return false;
     if(possible==required&&(d&~bit(p))&&!narrow(mid(a,p),~bit(p)))return false;
   }return true;
 }
 bool action(int a){
   actionCalls++;
   for(int p=0;p<ns;p++){
     Mask permitted=bit(p);if(xp&bit(p))permitted|=xp;if(yp&bit(p))permitted|=yp;
     Mask d=dom[mid(a,p)]&permitted,keep=0;
     while(d){int r=first(d);d&=d-1;if(dom[mid(a,r)]&bit(p))keep|=bit(r);}
     if(!narrow(mid(a,p),keep))return false;
     if(pop(dom[mid(a,p)])==1){int r=first(dom[mid(a,p)]);if(!narrow(mid(a,r),bit(p)))return false;}
   }
   if(!countside(a,full,4*pairs))return false;
   if(pop(xp)==xcount&&pop(yp)==ycount){if(firstExactDepth<0)firstExactDepth=currentDepth;if(!exactside(a,xp)||!exactside(a,yp))return false;}
   return true;
 }
 bool labelmatching(bool save=false){
   matchCalls++;if(affine)return affinetable(save);array<int,83> at;at.fill(-1);
   function<bool(int,Mask&)> aug=[&](int c,Mask&seen){Mask s=dom[I[c]]&~seen;
     while(s){int p=first(s);s&=s-1;seen|=bit(p);if(at[p]<0||aug(at[p],seen)){at[p]=c;return true;}}return false;};
   for(int c=0;c<ns;c++){Mask seen=0;if(!aug(c,seen))return false;}
   if(save)labelAt=at;
   // Singleton reservation is cheap and sound; the matching above detects
   // every Hall infeasibility, without claiming full Hall edge filtering.
   Mask singles=0;
   for(int c=0;c<ns;c++)if(pop(dom[I[c]])==1){if(singles&dom[I[c]])return false;singles|=dom[I[c]];}
   for(int c=0;c<ns;c++)if(pop(dom[I[c]])>1&&!narrow(I[c],~singles))return false;
   return true;
 }
 #include "ls1101_support.inc"
 bool propagate(){
   while(head<(int)q.size()){
     if((head&255)==0&&!clockok())return false;
     int task=q[head++];queued[task]=0;bool ok;
     if(task<(int)edges.size())ok=edges[task].a< -1?latentedge(task):edge(task);
     else if(task<bankTask)ok=action(task-edges.size());
     else if(task==bankTask)ok=bank();else if(task==matchTask)ok=labelmatching();
     else if(task<guardTask)ok=observation(task-obsTask);else if(task<neqTask)ok=guard(task-guardTask);else ok=inequality(task-neqTask);
     if(!ok){conflicts++;return false;}
   }q.clear();head=0;
   if(!sharedsupport())return false;
   if(!q.empty())return propagate();
   return true;
 }
 bool completeaction(int a,Mask side,int pairs,array<int,83>&out){
   if(!side)return pairs==0;
   if(pop(side)<2*pairs||pairs<0)return false;
   int p=first(side);Mask rest=side&~bit(p);
   if(dom[mid(a,p)]&bit(p)){out[p]=p;if(completeaction(a,rest,pairs,out))return true;}
   Mask options=rest&dom[mid(a,p)];while(options){int r=first(options);options&=options-1;
     if(!(dom[mid(a,r)]&bit(p)))continue;out[p]=r;out[r]=p;
     if(completeaction(a,rest&~bit(r),pairs-1,out))return true;
   }return false;
 }
 bool witness(){
   leaves++;if(!labelmatching(true))return false;
   for(int j=0;j<na;j++)answerB[j]=first(dom[B[j]]);
   for(int p=0;p<ns;p++)answerD[p]=labelAt[p];
   for(int a=0;a<na;a++){
     iota(answerM[a].begin(),answerM[a].end(),0);
     if(!completeaction(a,xp,pairs,answerM[a])||!completeaction(a,yp,pairs,answerM[a]))return false;
   }
   answerPlain=pt;
   for(int b=0;b<(int)pt.size();b++)for(int t=0;t<(int)pt[b].size();t++){
     if(pop(dom[CO+cls[b][t]])!=1)return false;answerPlain[b][t]=first(dom[CO+cls[b][t]]);}
   for(auto [c,d]:unequal)if(dom[CO+c]==dom[CO+d])return false;
   // Fresh physical permutation replay, not domain feasibility alone.
   for(int b=0;b<(int)pt.size();b++){
     auto deck=answerD;
     for(int t=0;t<(int)answerPlain[b].size();t++){
       int j=answerPlain[b][t];for(int u=max(0,t-3);u<t;u++)j+=answerPlain[b][u]+1;j%=na;
       if(deck[answerB[j]]!=ct[b][t])return false;
       array<int,83> next;for(int p=0;p<ns;p++)next[p]=deck[(p+1)%ns];
       if(t>=3){auto old=next;for(int p=0;p<ns;p++)next[p]=old[answerM[answerPlain[b][t-3]][p]];}
       deck=next;
     }
   }
   vector<int> flat;for(auto row:answerPlain)flat.insert(flat.end(),row.begin(),row.end());
   solutions.insert(flat);return !enumerateAll;
 }
 bool dfs(int depth=0){
   nodes++;currentDepth=depth;if(!clockok())return false;
   if(elapsed()>nextProgress){cerr<<"progress seconds="<<elapsed()<<" nodes="<<nodes<<" cuts="<<cuts<<" cubes="<<cubes<<" depth="<<depth<<"\n";nextProgress+=30;}
   if(!propagate())return false;
   int ol=0,oa=0,orr=0;
   for(int c=0;c<ns;c++)ol+=pop(dom[I[c]])>1;
   for(int j=0;j<na;j++)orr+=pop(dom[B[j]])>1;
   for(int i=0;i<na*ns;i++){oa+=pop(dom[MO+i])>1;if(pop(dom[MO+i])==1)everFixed[i]=1;}
   int ob=pop(xp)>xcount?pop(xp&~dom[RX]):0;ob+=pop(yp)>ycount?pop(yp&~dom[RY]):0;
   if(depth==0)rootOpenBank=ob;if(depth>=maxDepth)deepestOpenBank=ob;
   if(depth==0){rootOpenLabels=ol;rootOpenActions=oa;rootOpenReaders=orr;}
   if(depth>=maxDepth){maxDepth=depth;deepestOpenLabels=ol;deepestOpenActions=oa;deepestOpenReaders=orr;}
   int openLatent=0;for(int c=0;c<(int)classInitial.size();c++)openLatent+=pop(dom[CO+c])>1;
   if(depth==0)rootOpenLatent=openLatent;if(depth>=maxDepth)deepestOpenLatent=openLatent;minOpenLatent=min(minOpenLatent,openLatent);
   int choice=-1,best=1000000;
   if(supportOn&&latentFirst)for(int c=0;c<(int)classInitial.size();c++){int n=pop(dom[CO+c]);if(n>1&&n<=3&&n<best){best=n;choice=CO+c;}}
   if(choice>=0){earlyLatentBranches++;latentBranches++;}
   // Naming first, then physical bank membership, then readers, then actions.
   // Unobserved naming variables may now be assigned; this changes only order.
   for(int c=0;c<ns&&choice<CO;c++){int n=pop(dom[I[c]]);
     if(n>1&&n<best){best=n;choice=I[c];}}
   if(choice>=0&&choice<CO)namingBranches++;
   vector<int> uses(na*ns,0);array<int,83> siteUses{};
   for(auto e:edges){
     if(e.a< -1&&pop(dom[CO-2-e.a])==1)e.a=first(dom[CO-2-e.a]);if(e.a<0)continue;
     Mask s=Down(dom[e.u]),d=dom[e.v];
     if(pop(s)==1){uses[e.a*ns+first(s)]++;siteUses[first(s)]++;}
     if(pop(d)==1){uses[e.a*ns+first(d)]++;siteUses[first(d)]++;}
   }
   if(choice<0&&(pop(xp)>xcount||pop(yp)>ycount)){
     int role=-1,site=-1,score=-1;
     for(int r=0;r<2;r++){
       Mask possible=r?yp:xp,required=dom[r?RY:RX];
       if(pop(possible)==(r?ycount:xcount))continue;
       Mask opts=possible&~required;
       while(opts){int p=first(opts);opts&=opts-1;
         int value=siteUses[p]*1000+(ns-p)*2+(r==0);
         if(value>score){score=value;site=p;role=r;}}
     }
     if(site>=0){
       bankBranches++;int req=role?RY:RX,allow=role?AY:AX;
       for(int yes=1;yes>=0;yes--){size_t mark=trail.size();bool ok=true;
         if(yes){trail.push_back({req,dom[req]});dom[req]|=bit(site);enqueue(bankTask);}
         else ok=narrow(allow,~bit(site));
         if(ok&&dfs(depth+1))return true;undo(mark);if(cubeTimedout)return false;
       }return false;
     }
   }
   if(choice<0){
     best=1000000;
     for(int j=0;j<na;j++){int n=pop(dom[B[j]]);
       if(n>1&&n<best){best=n;choice=B[j];}}
     if(choice>=0)readerBranches++;
   }
   if(choice<0){
     best=1000000;
     for(int a=0;a<na;a++)for(int p=0;p<ns;p++)if(uses[a*ns+p]){
       int n=pop(dom[mid(a,p)]);if(n>1){int score=n*100-min(uses[a*ns+p]+softPriority[a],99);
         if(score<best){best=score;choice=mid(a,p);}}}
     if(choice>=0)actionBranches++;
   }
   if(choice<0){best=1000000;for(int c=0;c<(int)classInitial.size();c++){
     int count=pop(dom[CO+c]);if(count>1&&count<best){best=count;choice=CO+c;}}
     if(choice>=0)latentBranches++;
   }
   // Unobserved labels need no arbitrary guesses: matching completion below.
   if(choice<0)return witness();
   Mask options=dom[choice];vector<int> order;
   if(choice>=MO&&choice<MO+na*ns){int p=(choice-MO)%ns;if(options&bit(p)){order.push_back(p);options&=~bit(p);}}
   while(options){int p=first(options);options&=options-1;order.push_back(p);}
   for(int p:order){size_t mark=trail.size();if(narrow(choice,bit(p))&&dfs(depth+1))return true;undo(mark);if(cubeTimedout)return false;}
   return false;
 }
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
 void run(){
   start=chrono::steady_clock::now();buildlatent();supportInit();cubeDeadline=cap;cubes=1;
   dom.assign(CO+classInitial.size(),full);dom[RX]=dom[RY]=0;trail.clear();q.clear();head=0;fill(queued.begin(),queued.end(),0);xp=yp=ALL;
   bool ok=initialValid;
   for(int c=0;c<(int)classInitial.size();c++)ok=ok&&narrow(CO+c,classInitial[c]);
   for(int j=0;j<na;j++)if(fixedB[j]>=0)ok=ok&&narrow(B[j],bit(fixedB[j]));
   ok=ok&&narrow(B[0],bit(physicalOrigin));
   for(int c=0;c<ns;c++)if(fixedI[c]>=0)ok=ok&&narrow(I[c],bit(fixedI[c]));
   for(int a=0;a<na;a++)for(int p=0;p<ns;p++){
     Mask d=bit(p);if(p<=(ns==83?56:ns-1))for(int r=0;r<=(ns==83?56:ns-1);r++)d|=bit(r);
     if(fixedM[a*ns+p]>=0)d&=bit(fixedM[a*ns+p]);ok=ok&&narrow(mid(a,p),d);
   }
   enqueue(bankTask);enqueue(matchTask);for(int a=0;a<na;a++)enqueue(edges.size()+a);for(int e=0;e<(int)edges.size();e++)enqueue(e);
   for(int task=obsTask;task<(int)queued.size();task++)enqueue(task);
   if(ok&&dfs())solved=true;
   if(cubeTimedout)cubesCapped=1;
 }
 void output(string path){ofstream f(path);f<<"{\"status\":\""<<(solved?"SOLVED":timedout?"UNKNOWN_CAP":"UNSAT")<<"\",\"seconds\":"<<elapsed()
   <<",\"nodes\":"<<nodes<<",\"edge_calls\":"<<edgeCalls<<",\"bank_calls\":"<<bankCalls<<",\"action_calls\":"<<actionCalls
   <<",\"matching_calls\":"<<matchCalls<<",\"cuts\":"<<cuts<<",\"conflicts\":"<<conflicts<<",\"leaves\":"<<leaves
   <<",\"origin_cubes_started\":"<<cubes<<",\"origin_cubes_capped\":"<<cubesCapped<<",\"graph_nodes\":"<<V<<",\"graph_edges\":"<<edges.size();
   f<<",\"raw_nodes\":"<<rawNodes<<",\"raw_edges\":"<<rawEdges
     <<",\"transport_joins\":"<<transportJoins<<",\"fold_joins\":"<<foldJoins<<",\"fold_passes\":"<<foldPasses
     <<",\"exact_matching_calls\":"<<matchingExactCalls<<",\"max_depth\":"<<maxDepth
     <<",\"root_open_labels\":"<<rootOpenLabels<<",\"root_open_actions\":"<<rootOpenActions<<",\"root_open_readers\":"<<rootOpenReaders
     <<",\"deepest_open_labels\":"<<deepestOpenLabels<<",\"deepest_open_actions\":"<<deepestOpenActions<<",\"deepest_open_readers\":"<<deepestOpenReaders;
   f<<",\"root_open_bank_coordinates\":"<<rootOpenBank<<",\"deepest_open_bank_coordinates\":"<<deepestOpenBank
     <<",\"first_exact_matching_depth\":"<<firstExactDepth<<",\"naming_branches\":"<<namingBranches
     <<",\"bank_branches\":"<<bankBranches<<",\"reader_branches\":"<<readerBranches<<",\"action_branches\":"<<actionBranches;
   f<<",\"root_open_latent_classes\":"<<rootOpenLatent<<",\"deepest_open_latent_classes\":"<<deepestOpenLatent
    <<",\"minimum_open_latent_classes\":"<<minOpenLatent<<",\"latent_branches\":"<<latentBranches
    <<",\"latent_edge_calls\":"<<latentEdgeCalls<<",\"observation_calls\":"<<observationCalls<<",\"guard_calls\":"<<guardCalls<<",\"guard_activations\":"<<guardActive;
   supportOutput(f);
   if(solved){f<<",\"plaintext\":[";for(int b=0;b<(int)answerPlain.size();b++){f<<(b?",[":"[");for(int t=0;t<(int)answerPlain[b].size();t++)f<<(t?",":"")<<answerPlain[b][t];f<<"]";}f<<"]";}
   if(enumerateAll){f<<",\"class_set\":[";int k=0;for(auto row:solutions){f<<(k++?",[":"[");for(int t=0;t<(int)row.size();t++)f<<(t?",":"")<<row[t];f<<"]";}f<<"]";}
   int never=0;for(char v:everFixed)never+=!v;f<<",\"action_images_never_fixed\":"<<never<<",\"soft_priority_uses\":"<<softPriorityUses;
   if(solved){f<<",\"key\":{\"read\":[";for(int j=0;j<na;j++)f<<(j?",":"")<<answerB[j];
     f<<"],\"D\":[";for(int p=0;p<ns;p++)f<<(p?",":"")<<answerD[p];f<<"],\"swaps\":[";
     vector<int> sortedB(answerB.begin(),answerB.end());sort(sortedB.begin(),sortedB.end());Mask x=0,y=0;
     for(int i=0;i<xcount;i++)x|=bit(sortedB[i]);for(int p=0;pop(y)<ycount;p++)if(!binary_search(sortedB.begin(),sortedB.end(),p))y|=bit(p);
     for(int a=0;a<na;a++){f<<(a?",[":"[");int pairs=0;for(Mask side:{x,y})for(int p=0;p<ns;p++)if((side&bit(p))&&answerM[a][p]>p){f<<(pairs++?",":"")<<"["<<p<<","<<answerM[a][p]<<"]";}f<<"]";}f<<"]}";
   }f<<"}\n";
 }
};
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream probe(argv[1]);string mode;probe>>mode;probe.close();
 if(mode!="LATENT")return lb1095_full_main(argc,argv);
 ifstream in(argv[1]);in>>mode;LatentSolver s;int nb,nclasses,enumerate;
 in>>s.ns>>s.na>>s.pairs>>s.cap>>s.seed>>nb>>s.physicalOrigin>>s.affine>>enumerate;
 s.enumerateAll=enumerate;s.xcount=min(14,s.na);s.ycount=min(13,s.ns-s.na);
 s.full=(Mask(1)<<s.ns)-1;s.letters=(Mask(1)<<s.na)-1;
 s.pt.resize(nb);s.ct.resize(nb);s.cls.resize(nb);s.fixedI.resize(s.ns);s.fixedB.resize(s.na);s.fixedM.resize(s.na*s.ns);
 for(int&v:s.fixedI)in>>v;for(int&v:s.fixedB)in>>v;for(int&v:s.fixedM)in>>v;
 in>>nclasses;s.classInitial.assign(nclasses,s.letters);
 for(int c=0;c<nclasses;c++){int value;in>>value;if(value>=0)s.classInitial[c]=bit(value);if(value== -2)s.initialValid=false;}
 for(int b=0;b<nb;b++){int n;in>>n;s.pt[b].resize(n);s.ct[b].resize(n);s.cls[b].resize(n);
   for(int&v:s.pt[b])in>>v;for(int&v:s.ct[b])in>>v;for(int&v:s.cls[b])in>>v;}
 int np;in>>np;for(int i=0;i<np;i++){array<int,5> h;for(int&v:h)in>>v;s.passages.push_back(h);}
 int nn;in>>nn;for(int i=0;i<nn;i++){int c,d;in>>c>>d;s.unequal.push_back({c,d});}
 if(!in)return 3;s.stopfile=string(argv[1])+".STOP";s.run();s.output(argv[2]);cerr<<"done seconds="<<s.elapsed()<<" nodes="<<s.nodes<<"\n";return 0;
}
