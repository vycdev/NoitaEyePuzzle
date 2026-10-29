// Frozen detector and exact length-eight streaming closure counter, batched.
#define main old_counter_main
#include "repetition_counter_20261029.cpp"
#undef main
#include "redteam_detector_20261029.hpp"
#include <set>
#include <numeric>
int main(){int n;while(cin>>n){if(n!=9)return 2;vector<vector<int>>S(n);for(auto&s:S){int l;cin>>l;s.resize(l);for(int&x:s){cin>>x;if(x<0||x>=83)return 2;}}
 auto H=detect_independent(S);bodies=S;edges.clear();adj.assign(n,{});ranks.clear();
 closures=offyes=offno=timedyes=timedno=ge24=visits=relations=opportunities=0;begin_time=chrono::steady_clock::now();limit_s=3;visit_cap=2000000000;max_length=8;early_above=false;
 vector<bool>ae;set<int> offsets[9][9];int extra=0;
 for(int k=0;k<(int)H.size();k++){auto h=H[k];bool exact=(h.i==6&&h.j==7&&h.s==67&&h.t==70&&h.len==34)||(h.i==7&&h.j==8&&h.s==33&&h.t==32&&h.len==33)||(h.i==7&&h.j==8&&h.s==67&&h.t==65&&h.len==33)||(h.i==1&&h.j==2&&h.s==28&&h.t==33&&h.len==28)||(h.i==6&&h.j==8&&h.s==67&&h.t==68&&h.len==30);ae.push_back(exact);extra+=!exact;offsets[h.i][h.j].insert(h.t-h.s);
  Edge e{h.i,h.j,h.s,h.s+h.len,h.t-h.s,2*k,h.f},rev;rev.a=e.b;rev.b=e.a;rev.l=e.l+e.d;rev.r=e.r+e.d;rev.d=-e.d;rev.id=2*k+1;rev.f.fill(-1);for(int x=0;x<83;x++)if(e.f[x]>=0)rev.f[e.f[x]]=x;
  adj[e.a].push_back(edges.size());edges.push_back(e);adj[rev.a].push_back(edges.size());edges.push_back(rev);
 }
 int mx=0;for(auto&r:offsets)for(auto&o:r)mx=max(mx,(int)o.size());
 for(int i=0;i<(int)H.size();i++)for(int j=i+1;j<(int)H.size();j++)if(!(ae[i]&&ae[j]))for(int x=0;x<83;x++){auto&f=H[i].f;auto&g=H[j].f;if(f[x]>=0&&g[x]>=0&&f[g[x]]>=0&&g[f[x]]>=0){opportunities++;relations+=f[g[x]]!=g[f[x]];}}
 int tri=0,tfail=0;
 for(auto&a:edges)for(int bi:adj[a.b]){auto&b=edges[bi];if(b.b==a.a)continue;for(int ci:adj[b.b]){auto&c=edges[ci];if(c.b!=a.a||a.d+b.d+c.d)continue;int lo=max({a.l,b.l-a.d,c.l-a.d-b.d}),hi=min({a.r,b.r-a.d,c.r-a.d-b.d});if(lo>=hi)continue;bool seen[83]={};int good=0,bad=0;for(int t=lo;t<hi;t++){int x=S[a.a][t];if(seen[x])continue;seen[x]=true;int y=a.f[x],z=y<0?-1:b.f[y],w=z<0?-1:c.f[z];if(w==x)good++;else bad++;}if(!bad)tri=max(tri,good);tfail+=bad;}}
 int m=H.size();ranks.resize(m);vector<int>order(m);iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[](int a,int b){return to_string(2*a)+","<to_string(2*b)+",";});for(int i=0;i<m;i++)ranks[order[i]]=i;
 string status="ok";try{for(int s=0;s<n;s++){array<int,83>id;iota(id.begin(),id.end(),0);dfs(s,s,1<<s,0,S[s].size(),0,id,-1,0);}check();}catch(const exception&e){status=e.what();}
 cout<<"{\"passages\":"<<m<<",\"extras\":"<<extra<<",\"max_offsets\":"<<mx<<",\"closures\":"<<(status=="ok"?to_string(closures):"null")<<",\"noncommuting\":"<<relations<<",\"triangle_agreements\":"<<tri<<",\"triangle_failures\":"<<tfail<<",\"counter_status\":\""<<status<<"\",\"nodes\":"<<visits<<"}"<<endl;
}}
