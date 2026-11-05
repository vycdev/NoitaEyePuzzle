// Exact free-label Noita puzzle decoder. Paid reset labels are quotiented.
#include "fm1077_recipe.hpp"
#include <chrono>
#include <functional>
#include <set>
struct Node{int parent,y,depth;vector<int>child;};
struct State{Perm p;int prev;};
int main(int argc,char**argv){
 init();primePow[0]=1;for(int i=1;i<82;i++)primePow[i]=primePow[i-1]*2%83;
 string name=argv[1];double cap=atof(argv[2]);int limit=atoi(argv[3]),fault=argc>4?atoi(argv[4]):0;
 int N=argc>5?atoi(argv[5]):83,A=argc>6?atoi(argv[6]):27;
 bool NA=name=="AQ82"||name=="AT82"||name=="ABIT82"||name=="AQ41"||name=="DTRI"||name=="S3C7C41";
 bool enforce=NA&&name!="DTRI"&&name!="S3C7C41";Model m;if(!NA)m=model(name);if(name=="TINY"){m.n=N;m.bank.clear();for(int a=0;a<A;a++)m.bank.push_back(a);Perm p=ident(),q=ident();for(int i=0;i<N;i++)p[i]=(i+1)%N;swap(q[0],q[1]);m.gen={p,q};}
 vector<int>bank=NA?vector<int>(27):m.bank;if(NA)for(int a=0;a<A;a++)bank[a]=83*a/27;
 int B;cin>>B;vector<vector<int>>ct(B),paths(B);vector<Node>nodes(1,{-1,-1,0,{}});
 for(int bi=0;bi<B;bi++){auto&r=ct[bi];int n;cin>>n;r.resize(n);for(int&y:r)cin>>y;if(fault==3&&!r.empty())r.pop_back();int at=0;if(fault==2&&bi)at=paths[bi-1].back();for(int y:r){int next=-1;for(int z:nodes[at].child)if(nodes[z].y==y)next=z;if(next<0){next=nodes.size();nodes.push_back({at,y,nodes[at].depth+1,{}});nodes[at].child.push_back(next);}at=next;paths[bi].push_back(at);}}
 vector<State>states(nodes.size());vector<int>plain(nodes.size(),-1);Perm image,inv;image.fill(-1);inv.fill(-1);vector<int>front=nodes[0].child;
 auto start=chrono::steady_clock::now();bool timed=false,overflow=false;uint64_t visits=0,cores=0,leaves=0;vector<string>solutions;
 auto expired=[&](){if((visits&1023)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap)timed=true;return timed||overflow;};
 uint64_t coreHi=NA?82*82*82:1;
 for(uint64_t core=0;core<coreHi&&!timed&&!overflow;core++){
 int v=core%82,u=core/82%82,k=core/(82*82)+1;if(enforce&&!na_legal(name,k,u,v))continue;cores++;
 states[0]={ident(),0};image.fill(-1);inv.fill(-1);plain.assign(nodes.size(),-1);
 function<void(vector<int>&)>dfs=[&](vector<int>&f){visits++;if(expired())return;
 if(f.empty()){
  leaves++;if((int)solutions.size()>=limit){overflow=true;return;}
  Perm full=image;vector<int>unused;for(int y=0;y<N;y++)if(inv[y]<0)unused.push_back(y);int h=0;for(int j=0;j<N;j++)if(full[j]<0)full[j]=unused[h++];
  // Canonical reset0; free naming equals the initial physical labeling.
  string s="{\"key\":"+to_string(NA?core*83:0)+",\"naming\":[";for(int j=0;j<N;j++){if(j)s+=",";s+=to_string(full[j]);}s+="],\"text\":[";
  for(int b=0;b<B;b++){if(b)s+=",";s+="[";for(size_t t=0;t<paths[b].size();t++){if(t)s+=",";s+=to_string(plain[paths[b][t]]);}s+="]";}s+="]}";solutions.push_back(move(s));return;
 }
 int ix=0,best=28;vector<int>bestA;
 for(size_t z=0;z<f.size();z++){
  int node=f[z],y=nodes[node].y;const auto&st=states[nodes[node].parent];vector<int>choices;
  for(int a=0;a<A;a++){int site=bank[a];if(fault==1){auto act=NA?na_update(name,k,u,v,a,st.prev):m.gen[a%m.gen.size()];site=act[site];}int j=st.p[site];if((inv[y]>=0?inv[y]==j:image[j]<0))choices.push_back(a);}
  if(choices.empty())return;if((int)choices.size()<best){best=choices.size();ix=z;bestA=move(choices);if(best==1)break;}
 }
 int node=f[ix],y=nodes[node].y;auto st=states[nodes[node].parent];vector<int>next=f;next.erase(next.begin()+ix);next.insert(next.end(),nodes[node].child.begin(),nodes[node].child.end());
 for(int a:bestA){Perm act=NA?na_update(name,k,u,v,a,st.prev):m.gen[a%m.gen.size()];int j=st.p[fault==1?act[bank[a]]:bank[a]];bool added=inv[y]<0;if(added){image[j]=y;inv[y]=j;}State ns;for(int x=0;x<83;x++)ns.p[x]=st.p[act[x]];ns.prev=a;states[node]=ns;plain[node]=a;dfs(next);if(added){image[j]=-1;inv[y]=-1;}if(timed||overflow)return;}
 };
 dfs(front);
 }
 cout<<"{\"status\":\""<<(timed?"UNRESOLVED_TIME":overflow?"UNRESOLVED_STORAGE":"COMPLETE")<<"\",\"cores_visited\":"<<cores<<",\"core_domain\":"<<coreHi<<",\"nodes\":"<<visits<<",\"leaves_seen\":"<<leaves<<",\"witnesses\":[";for(size_t i=0;i<solutions.size();i++){if(i)cout<<',';cout<<solutions[i];}cout<<"]}\n";
}
