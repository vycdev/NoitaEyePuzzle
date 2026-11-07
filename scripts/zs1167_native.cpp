// Exact chronological successor-table puzzle solver. One thread; no language fit.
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
int lens[MAXB],ct[MAXB][MAXT],crib[MAXB][MAXT],flat[MAXB];
int best=0,besttotal=0;bool capped=false,found=false; U all;
chrono::steady_clock::time_point start;
ofstream trace; vector<vector<int>> keyset;
int md(int x){x%=n;return x<0?x+n:x;}
int first(U x){uint64_t lo=(uint64_t)x;return lo?__builtin_ctzll(lo):64+__builtin_ctzll((uint64_t)(x>>64));}
int pop(U x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
struct S{
 int x[MAXN],xi[MAXN],B[MAXA],bi[MAXN],e[MAXA],pos[MAXB],s[MAXB],p[MAXB][MAXT];
 S(){fill(x,x+MAXN,-1);fill(xi,xi+MAXN,-1);fill(B,B+MAXA,-1);fill(bi,bi+MAXN,-1);fill(e,e+MAXA,-1);fill(pos,pos+MAXB,0);fill(s,s+MAXB,0);for(auto &r:p)fill(r,r+MAXT,-1);}
};
S answer;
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
}
bool assignX(S &z,int g,int x){if(z.x[g]>=0)return z.x[g]==x;if(z.xi[x]>=0)return false;z.x[g]=x;z.xi[x]=g;return true;}
bool assignB(S &z,int a,int b){if(z.B[a]>=0)return z.B[a]==b;if(z.bi[b]>=0)return false;for(int c=0;c<A;c++)if(z.e[c]>=0 && md(z.e[c]+b)==0 && !mutant)return false;z.B[a]=b;z.bi[b]=a;return true;}
bool assignE(S &z,int a,int e){if(z.e[a]>=0)return z.e[a]==e;if(!mutant && z.bi[md(-e)]>=0)return false;if(mutant && z.B[a]>=0 && md(e+z.B[a])!=0)return false;z.e[a]=e;return true;}
int val(S &z,int v){return v<n?z.x[v]:v<n+A?z.e[v-n]:z.B[v-n-A];}
bool put(S &z,int v,int x){return v<n?assignX(z,v,x):v<n+A?assignE(z,v-n,x):assignB(z,v-n-A,x);}
// All choices are (named letter, reader site). With a known reader bank,
// the site is fixed and an observed coordinate determines its unique letter.
vector<pair<int,int>> letters(S &z,int b,int t,int s){
 vector<pair<int,int>> opts;int g=ct[b][t],want=crib[b][t];
 for(int a=0;a<A;a++){
  if(want>=0 && want!=a)continue;
  if(z.B[a]>=0){int x=md(z.B[a]+s);if((z.x[g]>=0 && z.x[g]!=x)||(z.x[g]<0 && z.xi[x]>=0))continue;opts.push_back({a,z.B[a]});}
  else if(z.x[g]>=0){int site=md(z.x[g]-s);if(z.bi[site]>=0)continue;bool ok=true;for(int c=0;c<A;c++)if(z.e[c]>=0 && md(site+z.e[c])==0 && !mutant)ok=false;if(ok)opts.push_back({a,site});}
  else for(int site=0;site<n;site++){
   if(z.bi[site]>=0||z.xi[md(site+s)]>=0)continue;bool ok=true;for(int c=0;c<A;c++)if(z.e[c]>=0 && md(site+z.e[c])==0 && !mutant)ok=false;
   if(ok)opts.push_back({a,site});
  }
 }
 return opts;
}
struct Branch{int type=-1,a=-1,b=-1,t=-1,s=0;U dom=0;vector<pair<int,int>> opts;};
bool propagate(S &z,Branch &branch){
 bool change=true;
 while(change){
  change=false;
  // Every fixed linear crib equation is an exact consequence, never a copy guess.
  for(auto &r:lin){int unknown=0,last=-1,coef=0,rhs=r[nv];for(int v=0;v<nv;v++)if(r[v]){int w=val(z,v);if(w<0){unknown++;last=v;coef=r[v];}else rhs=md(rhs-r[v]*w);}
   if(!unknown){if(rhs)return false;}
   else if(unknown==1){int inv=1;while(md(inv*coef)!=1)inv++;if(!put(z,last,md(rhs*inv)))return false;change=true;}
  }
  vector<Branch> front;U edom[MAXA];for(int a=0;a<A;a++){
   edom[a]=all;
   for(int b=0;b<A;b++)if(z.B[b]>=0&&!mutant)edom[a]&=~(U(1)<<md(-z.B[b]));
   if(mutant&&z.B[a]>=0)edom[a]=U(1)<<md(-z.B[a]);
   if(z.e[a]>=0)edom[a]&=U(1)<<z.e[a];
   if(!edom[a])return false;
  }
  for(int b=0;b<nb;b++){
   while(z.pos[b]<lens[b]){
    int t=z.pos[b],g=ct[b][t],s=z.s[b];vector<pair<int,int>> opts=letters(z,b,t,s);
    if(opts.empty())return false;
    if(opts.size()>1){Branch q;q.type=0;q.b=b;q.t=t;q.s=s;q.opts=move(opts);front.push_back(move(q));break;}
    auto [a,site]=opts[0];bool ch=z.x[g]<0||z.B[a]<0;
    if(!assignB(z,a,site)||!assignX(z,g,md(site+s)))return false;
    if(z.p[b][t]>=0&&z.p[b][t]!=a)return false;z.p[b][t]=a;change|=ch;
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
  if(prefix>best){best=prefix;trace<<"{\"assigned_walk_prefix\":"<<best<<",\"nodes\":"<<nodes<<"}\n";trace.flush();}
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
 nodes++;if((nodes&1023)==0 && chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){capped=true;return;}
 Branch q;if(!propagate(z,q))return;
 if(q.type<0){complete(z,0);return;}
 if(q.type==1){U d=q.dom;while(d){int e=first(d);d&=d-1;S w=z;if(assignE(w,q.a,e))dfs(w);if(capped||(found&&!enumerate_all))return;}}
 else for(auto [a,site]:q.opts){S w=z;int g=ct[q.b][q.t];if(assignB(w,a,site)&&assignX(w,g,md(site+q.s))){w.p[q.b][q.t]=a;dfs(w);}if(capped||(found&&!enumerate_all))return;}
}
int main(int argc,char**argv){
 start=chrono::steady_clock::now();ifstream in(argv[1]);ofstream out(argv[2]);trace.open(argv[3]);
 in>>n>>A>>nb>>mode>>enumerate_all>>mutant>>cap;all=(U(1)<<n)-1;S z;int off=0;
 for(int b=0;b<nb;b++){in>>lens[b];flat[b]=off;off+=lens[b];for(int t=0;t<lens[b];t++)in>>ct[b][t];for(int t=0;t<lens[b];t++)in>>crib[b][t];}
 for(int g=0;g<n;g++){int x;in>>x;if(x>=0&&!assignX(z,g,x))return 2;}
 for(int a=0;a<A;a++){int b;in>>b;if(b>=0&&!assignB(z,a,b))return 3;}
 for(int a=0;a<A;a++){int e;in>>e;if(e>=0&&!assignE(z,a,e))return 4;}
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
