// Step1170: preserved1167 exact puzzle consumer with optional soft proposal ordering.
// Hints never remove choices or change sound propagation.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using U=__uint128_t;
const int MAXN=83,MAXA=27,MAXB=9,MAXT=140;
int n,A,nb,mode,enumerate_all,mutant; double cap; uint64_t nodes=0,solutions=0;
uint32_t allA;
int lens[MAXB],ct[MAXB][MAXT],crib[MAXB][MAXT],flat[MAXB];
int best=0,besttotal=0;bool capped=false,found=false,noCrib=true; U all;
chrono::steady_clock::time_point start;
ofstream trace;string witnessPath; vector<vector<int>> keyset;
int md(int x){x%=n;return x<0?x+n:x;}
int first(U x){uint64_t lo=(uint64_t)x;return lo?__builtin_ctzll(lo):64+__builtin_ctzll((uint64_t)(x>>64));}
int pop(U x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
struct S{
 int x[MAXN],xi[MAXN],B[MAXA],bi[MAXN],e[MAXA],pos[MAXB],s[MAXB],p[MAXB][MAXT];
 U ed[MAXA]; uint32_t ad[MAXB][MAXT];
 S(){fill(x,x+MAXN,-1);fill(xi,xi+MAXN,-1);fill(B,B+MAXA,-1);fill(bi,bi+MAXN,-1);fill(e,e+MAXA,-1);fill(pos,pos+MAXB,0);fill(s,s+MAXB,0);for(auto &r:p)fill(r,r+MAXT,-1);for(auto &r:ad)fill(r,r+MAXT,allA);for(int a=0;a<MAXA;a++)ed[a]=all;}
};
S answer;
int hintX[MAXN],hintE[MAXA],hintP[MAXB][MAXT];
// Constant linear crib equations: coordinates and successor entries over Z/n.
// M2 also includes reader variables. Static RREF provides sound unit propagation.
int nv;vector<vector<int>> lin;
void addrow(vector<int> r){lin.push_back(r);}
void reduce(){
 int row=0;
 for(int col=0;col<nv && row<(int)lin.size();col++){
  int pivot=row;while(pivot<(int)lin.size()&&!lin[pivot][col])pivot++;
  if(pivot==(int)lin.size())continue;swap(lin[row],lin[pivot]);int inv=1;while(md(inv*lin[row][col])!=1)inv++;
  for(int c=col;c<=nv;c++)lin[row][c]=md(lin[row][c]*inv);
  for(int k=0;k<(int)lin.size();k++)if(k!=row && lin[k][col]){int z=lin[k][col];for(int c=col;c<=nv;c++)lin[k][c]=md(lin[k][c]-z*lin[row][c]);}
  row++;
 }
 lin.erase(remove_if(lin.begin(),lin.end(),[](auto &r){return all_of(r.begin(),r.end(),[](int v){return v==0;});}),lin.end());
}
bool assignX(S &z,int g,int x){if(z.x[g]>=0)return z.x[g]==x;if(z.xi[x]>=0)return false;z.x[g]=x;z.xi[x]=g;return true;}
bool assignB(S &z,int a,int b){if(z.B[a]>=0)return z.B[a]==b;if(z.bi[b]>=0)return false;for(int c=0;c<A;c++)if(z.e[c]>=0 && md(z.e[c]+b)==0 && !mutant)return false;z.B[a]=b;z.bi[b]=a;return true;}
bool assignE(S &z,int a,int e){if(z.e[a]>=0)return z.e[a]==e;if(!mutant && z.bi[md(-e)]>=0)return false;if(mutant && z.B[a]>=0 && md(e+z.B[a])!=0)return false;if(!(z.ed[a]&(U(1)<<e)))return false;z.e[a]=e;z.ed[a]=U(1)<<e;return true;}
int val(S &z,int v){return v<n?z.x[v]:v<n+A?z.e[v-n]:z.B[v-n-A];}
bool put(S &z,int v,int x){return v<n?assignX(z,v,x):v<n+A?assignE(z,v-n,x):assignB(z,v-n-A,x);}
// All choices are (named letter, reader site). With a known reader bank,
// the site is fixed and an observed coordinate determines its unique letter.
vector<pair<int,int>> letters(S &z,int b,int t,int s){
 vector<pair<int,int>> opts;int g=ct[b][t],want=crib[b][t];
 bool unusedNamed=false;
 for(int a=0;a<A;a++){
  if(mode==2&&!enumerate_all&&noCrib&&z.B[a]<0){if(unusedNamed)continue;unusedNamed=true;}
  if((want>=0 && want!=a)||!(z.ad[b][t]&(1u<<a)))continue;
  if(z.B[a]>=0){int x=md(z.B[a]+s);if((z.x[g]>=0 && z.x[g]!=x)||(z.x[g]<0 && z.xi[x]>=0))continue;opts.push_back({a,z.B[a]});}
  else if(z.x[g]>=0){int site=md(z.x[g]-s);if(z.bi[site]>=0)continue;bool ok=true;for(int c=0;c<A;c++)if(z.e[c]>=0 && md(site+z.e[c])==0 && !mutant)ok=false;if(ok)opts.push_back({a,site});}
  else for(int site=0;site<n;site++){
   if(z.bi[site]>=0||z.xi[md(site+s)]>=0)continue;bool ok=true;for(int c=0;c<A;c++)if(z.e[c]>=0 && md(site+z.e[c])==0 && !mutant)ok=false;
   if(ok)opts.push_back({a,site});
  }
 }
 return opts;
}
void saveWitness(S z,int prefix){
 // Complete only unobserved key entries. The processed plaintext prefix is
 // retained exactly; an independent literal-deck verifier certifies the receipt.
 for(int a=0;a<A;a++)if(z.B[a]<0){for(int b=0;b<n;b++){S w=z;if(assignB(w,a,b)){z=w;break;}}}
 for(int a=0;a<A;a++)if(z.e[a]<0){U dom=z.ed[a];while(dom){int e=first(dom);dom&=dom-1;if(assignE(z,a,e))break;}}
 for(int g=0;g<n;g++)if(z.x[g]<0)for(int x=0;x<n;x++)if(z.xi[x]<0){assignX(z,g,x);break;}
 ofstream w(witnessPath);
 w<<"{\"prefix\":"<<prefix<<",\"coord\":[";for(int g=0;g<n;g++){if(g)w<<',';w<<z.x[g];}w<<"],\"bank\":[";for(int a=0;a<A;a++){if(a)w<<',';w<<z.B[a];}w<<"],\"e\":[";for(int a=0;a<A;a++){if(a)w<<',';w<<z.e[a];}w<<"],\"plaintext\":[";int left=prefix;
 for(int b=0;b<nb;b++){if(b)w<<',';w<<'[';int end=min(lens[b],max(0,left));for(int t=0;t<end;t++){if(t)w<<',';w<<z.p[b][t];}w<<']';left-=lens[b];}w<<"]}\n";
}
struct Branch{int type=-1,a=-1,b=-1,t=-1,s=0;U dom=0;vector<pair<int,int>> opts;};
bool propagate(S &z,Branch &branch){
 bool change=true;
 while(change){
  change=false;
  bool fullB=true;for(int a=0;a<A;a++)fullB &= z.B[a]>=0;
  for(int a=0;a<A;a++){
   U dom=z.ed[a];if(!mutant)for(int b=0;b<A;b++)if(z.B[b]>=0)dom&=~(U(1)<<md(-z.B[b]));
   if(mutant&&z.B[a]>=0)dom&=U(1)<<md(-z.B[a]);
   if(!dom)return false;if(dom!=z.ed[a]){z.ed[a]=dom;change=true;}
   if(z.e[a]<0&&pop(dom)==1){if(!assignE(z,a,first(dom)))return false;change=true;}
  }
  // Unit arc propagation through all fixed-coordinate successor relations,
  // including future occurrences, rather than only the current walk frontier.
  if(fullB){
   uint32_t support[MAXA][MAXN];for(auto &r:support)fill(r,r+MAXN,UINT32_MAX);
   auto supportMask=[&](int a,int d){
    if(support[a][d]!=UINT32_MAX)return support[a][d];
    for(int q=0;q<a;q++)if(z.ed[q]==z.ed[a]&&support[q][d]!=UINT32_MAX)return support[a][d]=support[q][d];
    uint32_t mask=0;for(int q=0;q<A;q++)if(z.ed[a]&(U(1)<<md(d-z.B[q])))mask|=1u<<q;
    return support[a][d]=mask;
   };
   for(int b=0;b<nb;b++){
    if(lens[b]&&z.x[ct[b][0]]>=0){int a=z.bi[z.x[ct[b][0]]];if(a<0)return false;uint32_t mask=z.ad[b][0]&(1u<<a);if(!mask)return false;if(mask!=z.ad[b][0]){z.ad[b][0]=mask;change=true;}}
    for(int t=0;t<lens[b];t++){
     uint32_t aa=z.ad[b][t];if(z.p[b][t]>=0)aa&=1u<<z.p[b][t];if(!aa)return false;if(aa!=z.ad[b][t]){z.ad[b][t]=aa;change=true;}
     if(t+1>=lens[b])continue;
     int g=ct[b][t],h=ct[b][t+1];
     if(z.x[g]>=0&&z.x[h]>=0){
      int delta=md(z.x[h]-z.x[g]);uint32_t keep=0,next=0,left=aa;
      while(left){int a=__builtin_ctz(left);left&=left-1;uint32_t sup=supportMask(a,delta)&z.ad[b][t+1];if(sup){keep|=1u<<a;next|=sup;}}
      if(!keep||!next)return false;if(keep!=z.ad[b][t]){z.ad[b][t]=keep;change=true;}if(next!=z.ad[b][t+1]){z.ad[b][t+1]=next;change=true;}
      if(__builtin_popcount(keep)==1){int a=__builtin_ctz(keep);U allowed=0;uint32_t nn=next;while(nn){int c=__builtin_ctz(nn);nn&=nn-1;allowed|=U(1)<<md(delta-z.B[c]);}U dom=z.ed[a]&allowed;if(!dom)return false;if(dom!=z.ed[a]){z.ed[a]=dom;change=true;}if(pop(dom)==1&&z.e[a]<0){if(!assignE(z,a,first(dom)))return false;change=true;}}
     }
     if(__builtin_popcount(z.ad[b][t])==1&&__builtin_popcount(z.ad[b][t+1])==1){int a=__builtin_ctz(z.ad[b][t]),c=__builtin_ctz(z.ad[b][t+1]);if(z.e[a]>=0){int delta=md(z.e[a]+z.B[c]);if(z.x[g]>=0&&z.x[h]<0){if(!assignX(z,h,md(z.x[g]+delta)))return false;change=true;}else if(z.x[h]>=0&&z.x[g]<0){if(!assignX(z,g,md(z.x[h]-delta)))return false;change=true;}}}
    }
    if(lens[b]&&__builtin_popcount(z.ad[b][0])==1&&z.x[ct[b][0]]<0){int a=__builtin_ctz(z.ad[b][0]);if(!assignX(z,ct[b][0],z.B[a]))return false;change=true;}
   }
  }
  // Re-eliminate after coordinate/table assignments. Assigned old pivot
  // coordinates can imply new equations between the remaining free entries.
  // This is exact modular arithmetic over the prime puzzle ring.
  if(!lin.empty()){
   vector<vector<int>> eq=lin;
   for(auto &r:eq)for(int v=0;v<nv;v++)if(r[v]&&val(z,v)>=0){r[nv]=md(r[nv]-r[v]*val(z,v));r[v]=0;}
   int row=0;
   for(int col=0;col<nv&&row<(int)eq.size();col++){
    if(val(z,col)>=0)continue;int pivot=row;while(pivot<(int)eq.size()&&!eq[pivot][col])pivot++;
    if(pivot==(int)eq.size())continue;swap(eq[row],eq[pivot]);int inv=1;while(md(inv*eq[row][col])!=1)inv++;
    for(int c=col;c<=nv;c++)eq[row][c]=md(eq[row][c]*inv);
    for(int k=0;k<(int)eq.size();k++)if(k!=row&&eq[k][col]){int v=eq[k][col];for(int c=col;c<=nv;c++)eq[k][c]=md(eq[k][c]-v*eq[row][c]);}
    row++;
   }
   for(auto &r:eq){int unknown=0,last=-1,coef=0,rhs=r[nv];for(int v=0;v<nv;v++)if(r[v]){int w=val(z,v);if(w<0){unknown++;last=v;coef=r[v];}else rhs=md(rhs-r[v]*w);}
    if(!unknown){if(rhs)return false;}else if(unknown==1){int inv=1;while(md(inv*coef)!=1)inv++;if(!put(z,last,md(rhs*inv)))return false;change=true;}
   }
  }
  vector<Branch> front;U edom[MAXA];for(int a=0;a<A;a++){
   edom[a]=z.ed[a];
   for(int b=0;b<A;b++)if(z.B[b]>=0&&!mutant)edom[a]&=~(U(1)<<md(-z.B[b]));
   if(mutant&&z.B[a]>=0)edom[a]=U(1)<<md(-z.B[a]);
   if(z.e[a]>=0)edom[a]&=U(1)<<z.e[a];
   if(!edom[a])return false;
  }
  for(int b=0;b<nb;b++){
   while(z.pos[b]<lens[b]){
    int t=z.pos[b],g=ct[b][t],s=z.s[b];vector<pair<int,int>> opts=letters(z,b,t,s);
    if(opts.empty())return false;
    if(opts.size()>1){Branch q;q.type=0;q.b=b;q.t=t;q.s=s;q.opts=std::move(opts);front.push_back(std::move(q));break;}
    auto [a,site]=opts[0];bool ch=z.x[g]<0||z.B[a]<0;
    if(!assignB(z,a,site)||!assignX(z,g,md(site+s)))return false;
    if(z.p[b][t]>=0&&z.p[b][t]!=a)return false;z.p[b][t]=a;z.ad[b][t]=1u<<a;change|=ch;
    if(t+1==lens[b]){z.pos[b]++;change=true;continue;}
    if(z.e[a]>=0){z.s[b]=md(site+s+z.e[a]);z.pos[b]++;change=true;continue;}
    U options=0;U left=edom[a];while(left){int e=first(left);left&=left-1;if(!letters(z,b,t+1,md(site+s+e)).empty())options|=U(1)<<e;}
    edom[a]&=options;if(!edom[a])return false;
    Branch q;q.type=1;q.a=a;q.b=b;q.t=t;q.dom=edom[a];front.push_back(q);break;
   }
  }
  for(auto &q:front)if(q.type==1){q.dom=edom[q.a];if(pop(q.dom)==1){if(!assignE(z,q.a,first(q.dom)))return false;change=true;}}
  if(change)continue;
  if(front.empty()){branch.type=-1;return true;}
  // First occurrence in the packet's declared body order, no score-dependent ordering.
  branch=front[0];for(auto &q:front)if(flat[q.b]+q.t<flat[branch.b]+branch.t)branch=q;
  int prefix=0,total=0;bool blocked=false;
  for(int b=0;b<nb;b++){total+=z.pos[b];if(!blocked){prefix+=z.pos[b];if(z.pos[b]<lens[b])blocked=true;}}
  besttotal=max(besttotal,total);
  if(prefix>best){best=prefix;saveWitness(z,prefix);trace<<"{\"assigned_walk_prefix\":"<<best<<",\"nodes\":"<<nodes<<"}\n";trace.flush();}
 }
 return true;
}
void complete(S &z,int v){
 if(capped)return;
 if(v<n){if(z.x[v]>=0){complete(z,v+1);return;}for(int x=0;x<n;x++)if(z.xi[x]<0){S w=z;assignX(w,v,x);complete(w,v+1);if(found&&!enumerate_all)return;}return;}
 if(v<n+A){int a=v-n;if(z.B[a]>=0){complete(z,v+1);return;}for(int x=0;x<n;x++){S w=z;if(assignB(w,a,x)){complete(w,v+1);if(found&&!enumerate_all)return;}}return;}
 if(v<n+2*A){int a=v-n-A;if(z.e[a]>=0){complete(z,v+1);return;}for(int e=0;e<n;e++){S w=z;if(assignE(w,a,e)){complete(w,v+1);if(found&&!enumerate_all)return;}}return;}
 solutions++;found=true;answer=z;if(enumerate_all){vector<int> row;for(int i=0;i<n;i++)row.push_back(z.x[i]);for(int a=0;a<A;a++)row.push_back(md(z.B[a]+z.e[a]));for(int a=0;a<A;a++)row.push_back(z.B[a]);keyset.push_back(row);}
}
void dfs(S z){
 nodes++;if((nodes&63)==0 && chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){capped=true;return;}
 Branch q;if(!propagate(z,q))return;
 if(q.type<0){complete(z,0);return;}
 if(q.type==1){U d=q.dom;while(d){int e=(hintE[q.a]>=0 && (d&(U(1)<<hintE[q.a])))?hintE[q.a]:first(d);d&=~(U(1)<<e);S w=z;if(assignE(w,q.a,e))dfs(w);if(capped||(found&&!enumerate_all))return;}}
 else {stable_sort(q.opts.begin(),q.opts.end(),[&](auto u,auto v){int g=ct[q.b][q.t];auto score=[&](auto o){return 2*(o.first==hintP[q.b][q.t])+(md(o.second+q.s)==hintX[g]);};return score(u)>score(v);});for(auto [a,site]:q.opts){S w=z;int g=ct[q.b][q.t];if(assignB(w,a,site)&&assignX(w,g,md(site+q.s))){w.p[q.b][q.t]=a;dfs(w);}if(capped||(found&&!enumerate_all))return;}}
}
int main(int argc,char**argv){
 start=chrono::steady_clock::now();ifstream in(argv[1]);ofstream out(argv[2]);trace.open(argv[3]);witnessPath=string(argv[3])+".witness.json";
 in>>n>>A>>nb>>mode>>enumerate_all>>mutant>>cap;all=(U(1)<<n)-1;allA=(1u<<A)-1;S z;int off=0;
 for(int b=0;b<nb;b++){in>>lens[b];flat[b]=off;off+=lens[b];for(int t=0;t<lens[b];t++)in>>ct[b][t];for(int t=0;t<lens[b];t++)in>>crib[b][t];for(int t=0;t<lens[b];t++)if(crib[b][t]>=0){z.ad[b][t]=1u<<crib[b][t];noCrib=false;}}
 for(int g=0;g<n;g++){int x;in>>x;if(x>=0&&!assignX(z,g,x))return 2;}
 for(int a=0;a<A;a++){int b;in>>b;if(b>=0&&!assignB(z,a,b))return 3;}
 for(int a=0;a<A;a++){int e;in>>e;if(e>=0&&!assignE(z,a,e))return 4;}
 fill(hintX,hintX+MAXN,-1);fill(hintE,hintE+MAXA,-1);for(auto &r:hintP)fill(r,r+MAXT,-1);
 if(in.good()){for(int g=0;g<n;g++)in>>hintX[g];for(int a=0;a<A;a++)in>>hintE[a];for(int b=0;b<nb;b++)for(int t=0;t<lens[b];t++)in>>hintP[b][t];}
 nv=n+A+(mode==2?A:0);
 for(int b=0;b<nb;b++)for(int t=0;t<lens[b];t++)if(crib[b][t]>=0){
  int a=crib[b][t];if(t==0){vector<int>r(nv+1);r[ct[b][0]]=1;if(mode==1)r[nv]=z.B[a];else r[n+A+a]=md(-1);addrow(r);}
  else if(crib[b][t-1]>=0){int prev=crib[b][t-1];vector<int>r(nv+1);r[ct[b][t]]=md(r[ct[b][t]]+1);r[ct[b][t-1]]=md(r[ct[b][t-1]]-1);r[n+prev]=md(-1);if(mode==1)r[nv]=z.B[a];else r[n+A+a]=md(-1);addrow(r);}
 }
 reduce();bool immediate=false;
 if(!mutant)for(int b=0;b<nb;b++)for(int t=1;t<lens[b];t++)if(ct[b][t]==ct[b][t-1])immediate=true;
 if(!immediate)dfs(z);
 string status=found?(enumerate_all?(capped?"CAPPED":"COMPLETE"):"SAT"):(capped?"CAPPED":(enumerate_all?"COMPLETE":"UNSAT"));
 out<<"{\"status\":\""<<status<<"\",\"nodes\":"<<nodes<<",\"solutions\":"<<solutions<<",\"assigned_walk_prefix\":"<<best<<",\"assigned_walk_cells\":"<<besttotal<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"key_rows\":[";
 for(size_t i=0;i<keyset.size();i++){if(i)out<<',';out<<'[';for(size_t j=0;j<keyset[i].size();j++){if(j)out<<',';out<<keyset[i][j];}out<<']';}out<<']';
 if(found){out<<",\"coord\":[";for(int g=0;g<n;g++){if(g)out<<',';out<<answer.x[g];}out<<"],\"bank\":[";for(int a=0;a<A;a++){if(a)out<<',';out<<answer.B[a];}out<<"],\"e\":[";for(int a=0;a<A;a++){if(a)out<<',';out<<answer.e[a];}out<<"],\"plaintext\":[";for(int b=0;b<nb;b++){if(b)out<<',';out<<'[';for(int t=0;t<lens[b];t++){if(t)out<<',';out<<answer.p[b][t];}out<<']';}out<<']';}
 out<<"}\n";
}
