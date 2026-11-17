// Independent finite toy checker: the same exhaustive whole-row law as
// pr1380_toycheck.cpp, with a circular physical deck and sparse row updates.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
#include <sys/resource.h>
#include <pthread.h>
using namespace std;
struct Action{int len=0;array<array<int,4>,29>src{},dst{};};
struct State{array<int,29>base{},inv{};int off=0;};
int n,a;double cap;string out;vector<int>q,lookup,selected,flat,offsets;vector<vector<vector<int>>>banks;vector<vector<Action>>actions;vector<vector<int>>ct,crib;set<vector<vector<int>>>seen;uint64_t nodes=0,fails=0,branches=0,letters=0;auto beg=chrono::steady_clock::now();State initial;bool first_mode=false;vector<int>first_selected;
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-beg).count();}
struct Stop{};
void apply(State&s,int x,int j){s.off=(s.off+1)%n;const auto&act=actions[x][j];int vals[4];for(int i=0;i<act.len;++i)vals[i]=s.base[act.src[s.off][i]];for(int i=0;i<act.len;++i){int dst=act.dst[s.off][i];s.base[dst]=vals[i];s.inv[vals[i]]=dst;}}
void dfs(int b,int t,State deck){
 ++nodes;if((nodes&1023)==0){struct rusage ru{};getrusage(RUSAGE_SELF,&ru);if(ru.ru_maxrss>3ull*1024*1024*1024)throw runtime_error("RSS_CAP");if(elapsed()>cap)throw Stop();}
 while(b<int(ct.size())){
  while(t<int(ct[b].size())){
   ++letters;int pos=(deck.inv[ct[b][t]]-deck.off+n)%n;int x=lookup[pos];if(x<0||(crib[b][t]>=0&&crib[b][t]!=x)){++fails;return;}flat[offsets[b]+t]=x;
   if(selected[x]<0){for(size_t j=0;j<banks[x].size();++j){selected[x]=j;auto next=deck;apply(next,x,j);++branches;dfs(b,t+1,next);}selected[x]=-1;return;}
   apply(deck,x,selected[x]);++t;
  }++b;t=0;deck=initial;
 }
 vector<vector<int>>text;for(size_t b=0;b<ct.size();++b)text.emplace_back(flat.begin()+offsets[b],flat.begin()+offsets[b]+ct[b].size());seen.insert(text);if(first_selected.empty()){first_selected=selected;for(int&v:first_selected)if(v<0)v=0;}if(first_mode)throw Stop();
}
int main(int argc,char**argv){if(argc!=3&&argc!=4)return 2;first_mode=argc==4&&string(argv[3])=="first";pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);beg=chrono::steady_clock::now();out=argv[2];ifstream f(argv[1]);f>>n>>a>>cap;if(n>29)return 3;q.resize(n);for(int&x:q)f>>x;banks.resize(a);actions.resize(a);for(int x=0;x<a;++x){int size;f>>size;banks[x].resize(size,vector<int>(n));actions[x].resize(size);for(int j=0;j<size;++j){auto&row=banks[x][j];for(int&v:row)f>>v;auto&act=actions[x][j];for(int r=0;r<n;++r)if(row[r]!=r){int k=act.len++;if(k>=4)return 3;for(int off=0;off<n;++off){act.src[off][k]=(row[r]+off)%n;act.dst[off][k]=(r+off)%n;}}}}
 int m,total=0;f>>m;ct.resize(m);crib.resize(m);for(int b=0;b<m;++b){int len;f>>len;offsets.push_back(total);total+=len;ct[b].resize(len);crib[b].resize(len);for(int&x:ct[b])f>>x;for(int&x:crib[b])f>>x;}if(!f)return 3;flat.resize(total);lookup.assign(n,-1);for(int x=0;x<a;++x)lookup[n*x/a]=x;selected.assign(a,-1);for(int x=0;x<a;++x)if(banks[x].size()==1)selected[x]=0;for(int r=0;r<n;++r){initial.base[r]=q[r];initial.inv[q[r]]=r;}
 string status;try{dfs(0,0,initial);status=seen.empty()?"UNSAT":"ALL";}catch(Stop&){status=first_mode&&!seen.empty()?"SAT":"CAPPED";}struct rusage ru{};getrusage(RUSAGE_SELF,&ru);ofstream o(out);o.precision(17);o<<"{\"status\":\""<<status<<"\",\"elapsed_seconds\":"<<elapsed()<<",\"nodes\":"<<nodes<<",\"failures\":"<<fails<<",\"branches\":"<<branches<<",\"characters_checked\":"<<letters<<",\"distinct_texts\":"<<seen.size()<<",\"peak_rss_bytes\":"<<ru.ru_maxrss<<",\"texts\":[";bool first=true;for(auto&text:seen){if(!first)o<<',';first=false;o<<'[';bool f1=true;for(auto&row:text){if(!f1)o<<',';f1=false;o<<'[';for(size_t j=0;j<row.size();++j){if(j)o<<',';o<<row[j];}o<<']';}o<<']';}o<<"],\"witness\":";if(seen.empty())o<<"null";else{auto emit=[&](const vector<int>&row){o<<'[';for(size_t i=0;i<row.size();++i){if(i)o<<',';o<<row[i];}o<<']';};o<<"{\"q\":";emit(q);o<<",\"T\":[";for(int x=0;x<a;++x){if(x)o<<',';emit(banks[x][first_selected[x]]);}o<<"],\"plaintext\":[";auto&text=*seen.begin();for(size_t b=0;b<text.size();++b){if(b)o<<',';emit(text[b]);}o<<"]}";}o<<"}\n";
}
