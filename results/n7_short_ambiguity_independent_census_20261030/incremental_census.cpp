// Independent lazy-action census. Input: N, body count, then length and cards
// for each body. Output: one JSON line per anonymous class. N5 and N7 only;
// this program calculates physical counts, not a prior.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
struct Witness { array<int,3> bank; vector<int> s; array<array<int,2>,3> pair; vector<int> text; };
struct Entry { map<array<int,3>,uint64_t> counts; Witness witness; bool seen=false; };
int n; vector<vector<int>> cipher; map<vector<int>,Entry> classes; uint64_t leaves=0;
array<int,3> bank; vector<int> s; vector<array<int,2>> swaps;
array<vector<int>,3> valid; array<int,3> selected; vector<int> text;
vector<int> apply(const vector<int>& deck,int q) {
 auto a=swaps[q]; vector<int> r(n); for(int i=0;i<n;i++){int x=i; if(i==a[0])x=a[1];else if(i==a[1])x=a[0]; r[i]=deck[s[x]];}return r;
}
void record() {
 vector<int> canon, names(3,-1); int next=0; for(int a:text){if(names[a]<0)names[a]=next++;canon.push_back(names[a]);}
 int k=0,nf=0,ng=0; for(int x:bank) if(find(bank.begin(),bank.end(),s[x])==bank.end())k++;
 for(int a=0;a<3;a++){auto p=swaps[selected[a]]; bool x=find(bank.begin(),bank.end(),p[0])!=bank.end(),y=find(bank.begin(),bank.end(),p[1])!=bank.end();nf+=x&&y;ng+=!x&&!y;}
 auto &e=classes[canon]; e.counts[{k,nf,ng}]++;leaves++;
 if(!e.seen){e.seen=true;e.witness={bank,s,{},text};for(int a=0;a<3;a++)e.witness.pair[a]=swaps[selected[a]];}
}
void complete(int a){if(a==3){record();return;}if(selected[a]>=0){complete(a+1);return;}for(int q:valid[a]){selected[a]=q;complete(a+1);}selected[a]=-1;}
void walk(int body,int t,const vector<int>& deck){
 if(body==(int)cipher.size()){complete(0);return;}
 if(t==(int)cipher[body].size()){vector<int>d(n);iota(d.begin(),d.end(),0);walk(body+1,0,d);return;}
 auto it=find(deck.begin(),deck.end(),cipher[body][t]);if(it==deck.end())return;int site=it-deck.begin();auto jt=find(bank.begin(),bank.end(),site);if(jt==bank.end())return;int a=jt-bank.begin();
 text.push_back(a);if(selected[a]>=0)walk(body,t+1,apply(deck,selected[a]));else{for(int q:valid[a]){selected[a]=q;walk(body,t+1,apply(deck,q));}selected[a]=-1;}text.pop_back();
}
void arrayout(const vector<int>& v){cout<<'[';for(size_t i=0;i<v.size();i++){if(i)cout<<',';cout<<v[i];}cout<<']';}
int main(){int b;if(!(cin>>n>>b)||!(n==5||n==7)||b<1)return 2;cipher.resize(b);for(auto &v:cipher){int len;cin>>len;v.resize(len);for(int &x:v){cin>>x;if(x<0||x>=n)return 2;}}
 for(int x=0;x<n;x++)for(int y=x+1;y<n;y++)swaps.push_back({x,y});
 for(int x=0;x<n;x++)for(int y=x+1;y<n;y++)for(int z=y+1;z<n;z++){bank={x,y,z};if(find(bank.begin(),bank.end(),cipher[0][0])==bank.end())continue;s.resize(n);iota(s.begin(),s.end(),0);do{
  for(int a=0;a<3;a++){valid[a].clear();for(int q=0;q<(int)swaps.size();q++){auto p=swaps[q];bool ok=true;for(int r:bank){int src=r==p[0]?p[1]:r==p[1]?p[0]:r;if(s[src]==bank[a])ok=false;}if(ok)valid[a].push_back(q);}}
  if(valid[0].empty()||valid[1].empty()||valid[2].empty())continue;selected={-1,-1,-1};vector<int>deck(n);iota(deck.begin(),deck.end(),0);walk(0,0,deck);
 }while(next_permutation(s.begin(),s.end()));}
 for(auto const& [key,e]:classes){cout<<"{\"class\":";arrayout(key);cout<<",\"coefficients\":[";bool first=true;for(auto const& [q,c]:e.counts){if(!first)cout<<',';first=false;cout<<'['<<q[0]<<','<<q[1]<<','<<q[2]<<','<<c<<']';}cout<<"],\"bank\":["<<e.witness.bank[0]<<','<<e.witness.bank[1]<<','<<e.witness.bank[2]<<"],\"shuffle\":";arrayout(e.witness.s);cout<<",\"pairs\":[";for(int a=0;a<3;a++){if(a)cout<<',';cout<<'['<<e.witness.pair[a][0]<<','<<e.witness.pair[a][1]<<']';}cout<<"],\"text\":";arrayout(e.witness.text);cout<<"}\n";}
 cerr<<"complete classes="<<classes.size()<<" keys="<<leaves<<"\n";
}
