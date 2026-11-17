// Independent exhaustive finite row-bank check on the already opened EN1 toy.
// Assign a whole row only when its letter is first emitted. Unused rows cannot
// affect the text; completing them with the first legal bank row is exact.
#include <algorithm>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
#include <sys/resource.h>
#include <pthread.h>
using namespace std;
int n,a;double cap;string out;vector<int>q,lookup,selected;vector<vector<vector<int>>>banks;vector<vector<int>>ct,crib;set<vector<vector<int>>>seen;uint64_t nodes=0,fails=0,branches=0,letters=0;auto beg=chrono::steady_clock::now();
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-beg).count();}
struct Stop{};
void dfs(int b,int t,vector<int>deck,vector<vector<int>>text){
 ++nodes;if((nodes&1023)==0){struct rusage ru{};getrusage(RUSAGE_SELF,&ru);if(ru.ru_maxrss>3ull*1024*1024*1024)throw runtime_error("RSS_CAP");if(elapsed()>cap)throw Stop();}
 while(b<int(ct.size())){
  while(t<int(ct[b].size())){
   ++letters;int y=ct[b][t];auto it=find(deck.begin(),deck.end(),y);int x=lookup[it-deck.begin()];if(x<0||(crib[b][t]>=0&&crib[b][t]!=x)){++fails;return;}
   text[b].push_back(x);
   if(selected[x]<0){
    for(size_t j=0;j<banks[x].size();++j){selected[x]=j;auto next=deck;auto&row=banks[x][j];for(int r=0;r<n;++r)next[r]=deck[(row[r]+1)%n];++branches;dfs(b,t+1,std::move(next),text);}
    selected[x]=-1;return;
   }
   auto old=deck;const auto&row=banks[x][selected[x]];for(int r=0;r<n;++r)deck[r]=old[(row[r]+1)%n];++t;
  }
  ++b;t=0;deck=q;
 }
 seen.insert(text);
}
int main(int argc,char**argv){if(argc!=3)return 2;pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);beg=chrono::steady_clock::now();out=argv[2];ifstream f(argv[1]);f>>n>>a>>cap;q.resize(n);for(int&x:q)f>>x;banks.resize(a);for(auto&bank:banks){int size;f>>size;bank.resize(size,vector<int>(n));for(auto&row:bank)for(int&x:row)f>>x;}int m;f>>m;ct.resize(m);crib.resize(m);for(int b=0;b<m;++b){int len;f>>len;ct[b].resize(len);crib[b].resize(len);for(int&x:ct[b])f>>x;for(int&x:crib[b])f>>x;}if(!f)return 3;lookup.assign(n,-1);for(int x=0;x<a;++x)lookup[n*x/a]=x;selected.assign(a,-1);for(int x=0;x<a;++x)if(banks[x].size()==1)selected[x]=0;
 string status;try{dfs(0,0,q,vector<vector<int>>(m));status=seen.empty()?"UNSAT":"ALL";}catch(Stop&){status="CAPPED";}struct rusage ru{};getrusage(RUSAGE_SELF,&ru);ofstream o(out);o.precision(17);o<<"{\"status\":\""<<status<<"\",\"elapsed_seconds\":"<<elapsed()<<",\"nodes\":"<<nodes<<",\"failures\":"<<fails<<",\"branches\":"<<branches<<",\"characters_checked\":"<<letters<<",\"distinct_texts\":"<<seen.size()<<",\"peak_rss_bytes\":"<<ru.ru_maxrss<<",\"texts\":[";bool first=true;for(auto&text:seen){if(!first)o<<',';first=false;o<<'[';bool f1=true;for(auto&row:text){if(!f1)o<<',';f1=false;o<<'[';for(size_t j=0;j<row.size();++j){if(j)o<<',';o<<row[j];}o<<']';}o<<']';}o<<"]}\n";
}
