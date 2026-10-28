// Exact finite partial-map word enumeration. Single-threaded, no completion.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
struct Edge{array<int,83> m;int i,j,start,end,offset,packet,id;bool extra;};
struct State{vector<pair<int,int>> p;bool extra=false,pos=true,back=false;int first=-1,last=-1,packet=-999,shift=0,lo=-1000000,hi=1000000;vector<int>w;};
vector<Edge>E;set<array<int,83>> distinctAll,distinctExtra;long long identities[5],idExtra[5],posIdent[5],backIdent[5],nodes[5];vector<vector<int>> witnesses;long long inheritedConj,inheritedProd,notInherited;
bool timed(const vector<int>&w){if(w.empty())return false;int shift=0,lo=-1000000,hi=1000000;for(int j=0;j<(int)w.size();j++){const auto&e=E[w[j]];if(j&&(E[w[j-1]].j!=e.i||E[w[j-1]].packet!=e.packet))return false;lo=max(lo,e.start-shift);hi=min(hi,e.end-shift);shift+=e.offset;}return E[w[0]].i==E[w.back()].j&&shift==0&&lo<hi;}
int inherited(const int *word,int n){vector<int>w(word,word+n),q=w;while(q.size()>1&&((q.front()^1)==q.back())){q.erase(q.begin());q.pop_back();}for(int k=0;k<(int)q.size();k++){rotate(q.begin(),q.begin()+1,q.end());if(timed(q))return 1;}for(int k=0;k<n;k++){rotate(w.begin(),w.begin()+1,w.end());for(int j=1;j<n;j++)if(timed(vector<int>(w.begin(),w.begin()+j))&&timed(vector<int>(w.begin()+j,w.end())))return 2;}return 0;}
struct FastState{int xs[83],ys[83],n;bool extra,pos,back;int first,last,packet,shift,lo,hi,w[4];};
FastState stackState[5];
void fastdfs(int depth){
 if(depth==4)return;const FastState &s=stackState[depth];FastState &t=stackState[depth+1];
 for(int k=0;k<(int)E.size();k++){
  const Edge &e=E[k];int n=0;
  for(int z=0;z<s.n;z++){int y=e.m[s.ys[z]];if(y>=0){t.xs[n]=s.xs[z];t.ys[n]=y;n++;}}
  if(n<3)continue;t.n=n;nodes[depth+1]++;
  t.extra=s.extra||e.extra;t.back=s.back||(depth&&((s.w[depth-1]^1)==k));
  for(int z=0;z<depth;z++)t.w[z]=s.w[z];t.w[depth]=k;
  t.packet=depth?s.packet:e.packet;t.first=depth?s.first:e.i;t.last=e.j;t.shift=s.shift+e.offset;
  t.pos=s.pos&&(!depth||(s.last==e.i&&s.packet==e.packet));t.lo=max(s.lo,e.start-s.shift);t.hi=min(s.hi,e.end-s.shift);t.pos=t.pos&&t.lo<t.hi;
  if(n>=10){array<int,83>a;a.fill(-1);for(int z=0;z<n;z++)a[t.xs[z]]=t.ys[z];distinctAll.insert(a);if(t.extra)distinctExtra.insert(a);}
  bool identity=true;for(int z=0;z<n;z++)if(t.xs[z]!=t.ys[z]){identity=false;break;}
  if(identity){if(t.back)backIdent[depth+1]++;else if(t.pos&&t.first==t.last&&t.shift==0)posIdent[depth+1]++;else{identities[depth+1]++;if(t.extra)idExtra[depth+1]++;int cause=inherited(t.w,depth+1);inheritedConj+=cause==1;inheritedProd+=cause==2;notInherited+=cause==0;if(witnesses.size()<30)witnesses.push_back(vector<int>(t.w,t.w+depth+1));}}
  fastdfs(depth+1);
 }
}
struct DSU{array<int,83>p;DSU(){for(int x=0;x<83;x++)p[x]=x;}int root(int x){return p[x]==x?x:p[x]=root(p[x]);}void join(int x,int y){p[root(x)]=root(y);}};
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);int sets;cin>>sets;for(int trial=0;trial<sets;trial++){
 int n;cin>>n;E.clear();vector<int>cycleLens,pathLens,fixed(n),cy(n);vector<vector<vector<int>>>allCycles(n),allPaths(n);DSU dsu;array<bool,83> touched{};int cycleExtra=0,fixedExtra=0;
 for(int j=0;j<n;j++){Edge f,b;int ae,size;cin>>f.i>>f.j>>f.start>>f.end>>f.offset>>f.packet>>ae>>size;f.id=j;f.extra=!ae;f.m.fill(-1);b=f;b.i=f.j;b.j=f.i;b.start=f.start+f.offset;b.end=f.end+f.offset;b.offset=-f.offset;b.m.fill(-1);
 for(int k=0;k<size;k++){int x,y;cin>>x>>y;f.m[x]=y;b.m[y]=x;dsu.join(x,y);touched[x]=touched[y]=true;}
 array<bool,83>seen{};for(int x=0;x<83;x++)if(f.m[x]>=0&&b.m[x]<0){vector<int>v{x};seen[x]=true;int y=x;while(f.m[y]>=0){y=f.m[y];v.push_back(y);seen[y]=true;}allPaths[j].push_back(v);pathLens.push_back((int)v.size()-1);}
 for(int x=0;x<83;x++)if(f.m[x]>=0&&!seen[x]){vector<int>v;int y=x;do{v.push_back(y);seen[y]=true;y=f.m[y];}while(y!=x);allCycles[j].push_back(v);cy[j]++;cycleLens.push_back(v.size());fixed[j]+=v.size()==1;}
 if(!ae){cycleExtra+=cy[j];fixedExtra+=fixed[j];}E.push_back(f);E.push_back(b);
 }
 int comm=0,commDen=0,clusterFail=0,clusterDen=0;vector<array<int,4>>commWitness;
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){auto &a=E[2*i],&b=E[2*j];for(int x=0;x<83;x++)if(a.m[x]>=0&&b.m[x]>=0&&a.m[b.m[x]]>=0&&b.m[a.m[x]]>=0){bool fail=a.m[b.m[x]]!=b.m[a.m[x]];if(a.extra||b.extra){commDen++;comm+=fail;if(fail&&commWitness.size()<20)commWitness.push_back({i,j,x,a.m[b.m[x]]});}if(a.i==1&&a.j==2&&b.i==1&&b.j==2){clusterDen++;clusterFail+=fail;}}}
 vector<vector<int>>comps;for(int x=0;x<83;x++)if(dsu.root(x)==x){vector<int>c;for(int y=0;y<83;y++)if(dsu.root(y)==x)c.push_back(y);comps.push_back(c);}sort(comps.begin(),comps.end(),[](auto&a,auto&b){return a.size()>b.size();});
 distinctAll.clear();distinctExtra.clear();array<int,83>id;for(int x=0;x<83;x++)id[x]=x;distinctAll.insert(id);fill(identities,identities+5,0);fill(idExtra,idExtra+5,0);fill(posIdent,posIdent+5,0);fill(backIdent,backIdent+5,0);fill(nodes,nodes+5,0);witnesses.clear();inheritedConj=inheritedProd=notInherited=0;FastState &s=stackState[0];s.n=83;s.extra=false;s.pos=true;s.back=false;s.first=s.last=-1;s.packet=-999;s.shift=0;s.lo=-1000000;s.hi=1000000;for(int x=0;x<83;x++){s.xs[x]=s.ys[x]=x;}fastdfs(0);
 cout<<"{\"trial\":"<<trial<<",\"maps\":"<<n<<",\"closed_cycles_extra\":"<<cycleExtra<<",\"fixed_points_extra\":"<<fixedExtra<<",\"largest_union_component\":"<<(comps.empty()?0:comps[0].size())<<",\"identity_words_extra\":"<<idExtra[1]+idExtra[2]+idExtra[3]+idExtra[4]<<",\"identity_words_all\":"<<identities[1]+identities[2]+identities[3]+identities[4]<<",\"distinct_maps_ge10_extra\":"<<distinctExtra.size()<<",\"distinct_maps_ge10_all\":"<<distinctAll.size()<<",\"commutation_failures_extra\":"<<comm<<",\"commutation_opportunities_extra\":"<<commDen<<",\"cluster_power_obstruction\":"<<(clusterFail>0)<<",\"cluster_commutation_failures\":"<<clusterFail<<",\"cluster_commutation_opportunities\":"<<clusterDen<<",\"touched\":"<<count(touched.begin(),touched.end(),true)<<",\"components\":[";
 for(int i=0;i<(int)comps.size();i++){if(i)cout<<",";cout<<"[";for(int j=0;j<(int)comps[i].size();j++){if(j)cout<<",";cout<<comps[i][j];}cout<<"]";}cout<<"],\"map_structure\":[";
 auto lists=[&](const vector<vector<int>>&vv){cout<<"[";for(int i=0;i<(int)vv.size();i++){if(i)cout<<",";cout<<"[";for(int j=0;j<(int)vv[i].size();j++){if(j)cout<<",";cout<<vv[i][j];}cout<<"]";}cout<<"]";};
 for(int i=0;i<n;i++){if(i)cout<<",";cout<<"{\"id\":"<<i<<",\"cycles\":";lists(allCycles[i]);cout<<",\"paths\":";lists(allPaths[i]);cout<<",\"closed_parity\":";int parity=0;for(auto &v:allCycles[i])parity^=((int)v.size()-1)%2;cout<<parity<<"}";}
 cout<<"],\"identity_conjugates_of_timed\":"<<inheritedConj<<",\"identity_products_of_timed\":"<<inheritedProd<<",\"identity_not_inherited\":"<<notInherited<<",\"identity_witness_words\":";lists(witnesses);cout<<",\"identity_by_length\":[";for(int i=1;i<=4;i++){if(i>1)cout<<",";cout<<identities[i];}cout<<"],\"excluded_positional_by_length\":[";for(int i=1;i<=4;i++){if(i>1)cout<<",";cout<<posIdent[i];}cout<<"],\"excluded_backtrack_by_length\":[";for(int i=1;i<=4;i++){if(i>1)cout<<",";cout<<backIdent[i];}cout<<"]}"<<endl;
 }
}
