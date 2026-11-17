// Exact known-prefix confidence for the synthetic29-card reset-deck puzzle.
// Exhausts every legal single-row counterfactual. No suffix text or answer input.
#define main frozen_1298_main
#include "tt1298_search.cpp"
#undef main
#include <array>
#include <cstdint>
#include <iomanip>
struct Move {array<int,4> dst{},src{};int z=0;};
Move compact(const vector<int>& row){Move t;for(int i=0;i<int(row.size());++i)if(row[i]!=i){t.dst[t.z]=i;t.src[t.z]=row[i];++t.z;}return t;}
int main(int argc,char**argv){
 if(argc!=3)return 2;
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 auto beg=Clock::now();ifstream in(argv[1]);int N,A,M;in>>N>>A>>M;vector<int> readers(A),q(N);vector<vector<int>> T(A,vector<int>(N)),text(M),cipher(M);
 for(auto&v:readers)in>>v;for(auto&v:q)in>>v;for(auto&r:T)for(auto&v:r)in>>v;
 int total=0;for(int b=0;b<M;++b){int len;in>>len;total+=len;text[b].resize(len);cipher[b].resize(len);for(auto&v:text[b])in>>v;for(auto&v:cipher[b])in>>v;}
 if(!in||N>29)return 3;
 vector<Move> moves;for(auto&r:T)moves.push_back(compact(r));
 auto score=[&](int change,const Move&alt,int bound){
  int hits=0,left=total;
  for(int b=0;b<M;++b){array<int,29> d{};for(int r=0;r<N;++r)d[r]=q[r];int head=0;
   for(int t=0;t<int(text[b].size());++t){int x=text[b][t],r=readers[x]+head;if(r>=N)r-=N;hits+=d[r]==cipher[b][t];--left;if(hits+left<bound)return -1;
    if(++head==N)head=0;const Move&mv=x==change?alt:moves[x];array<int,4> vals{};
    for(int j=0;j<mv.z;++j){int s=mv.src[j]+head;if(s>=N)s-=N;vals[j]=d[s];}
    for(int j=0;j<mv.z;++j){int v=mv.dst[j]+head;if(v>=N)v-=N;d[v]=vals[j];}
   }
  }return hits;
 };
 int baseline=score(-1,Move{},-1);ofstream o(argv[2]);o<<setprecision(17)<<"{\"baseline_hits\":"<<baseline<<",\"total\":"<<total<<",\"rows\":[";
 for(int x=1;x<A;++x){
  int best=-1,bestother=-1;uint64_t count=0,ties=0;vector<int> bestrow;vector<int> id(N);iota(id.begin(),id.end(),0);
  auto candidate=[&](const vector<int>&r){for(int p:readers)if((r[p]+1)%N==readers[x])return; ++count;Move mv=compact(r);int z=score(x,mv,bestother);if(z<0)return;
   if(z>best){best=z;bestrow=r;ties=1;}else if(z==best)++ties;
   if(r!=T[x])bestother=max(bestother,z);
  };
  candidate(id);
  for(int u=0;u<N;++u)for(int v=u+1;v<N;++v)for(int w=v+1;w<N;++w){
   auto r=id;r[u]=v;r[v]=w;r[w]=u;candidate(r);r=id;r[u]=w;r[w]=v;r[v]=u;candidate(r);
   for(int z=w+1;z<N;++z){r=id;swap(r[u],r[v]);swap(r[w],r[z]);candidate(r);r=id;swap(r[u],r[w]);swap(r[v],r[z]);candidate(r);r=id;swap(r[u],r[z]);swap(r[v],r[w]);candidate(r);}
  }
  if(x>1)o<<',';o<<"{\"letter\":"<<x<<",\"legal_candidates\":"<<count<<",\"best_hits\":"<<best<<",\"best_other_hits\":"<<bestother<<",\"ties\":"<<ties<<",\"best_row\":[";
  for(int r=0;r<N;++r){if(r)o<<',';o<<bestrow[r];}o<<"]}";o.flush();
 }
 o<<"],\"seconds\":"<<chrono::duration<double>(Clock::now()-beg).count()<<",\"status\":\"EXHAUSTIVE\"}\n";
}
