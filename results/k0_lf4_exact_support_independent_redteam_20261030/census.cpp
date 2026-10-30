#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
struct Key {array<int,6> p,q; int parity;};
int N; string dir; vector<Key> keys; map<string,string> seen[2][3][11];
int parity(array<int,6> p){int x=0;for(int i=0;i<N;i++)for(int j=i+1;j<N;j++) x^=p[i]>p[j]; return x;}
string kernel(const vector<int>& y){int m[6];fill(m,m+6,-1);int k=0;string s;for(int a:y){if(m[a]<0)m[a]=k++;s+=char('0'+m[a]);}return s;}
string ps(array<int,6> p){string s;for(int i=0;i<N;i++)s+=char('0'+p[i]);return s;}
void walk(const Key& key,int reader,int level,array<int,6> deck,int prev,vector<int> h,vector<int> out,string word){
 string raw; for(int x:out) raw+=char('0'+x); string k=kernel(out), cert=ps(key.p)+" " +ps(key.q)+" "+(word.empty()?"-":word)+" "+(raw.empty()?"-":raw);
 for(int mode=0;mode<3;mode++) if(mode==0|| (key.parity>=0 && (mode==1||key.parity==(N-1)%2))) seen[reader][mode][level].emplace(k,cert);
 if(level==10)return;
 for(int a=0;a<2;a++) {int site=reader?((accumulate(h.begin(),h.end(),0)-a+20)%2):a; int y=deck[site]; if(prev>=0){int loc=find(deck.begin(),deck.begin()+N,prev)-deck.begin();if(loc<2){if(site==loc)y=deck[2];else if(site==2)y=deck[loc];}}
 auto d=deck; auto &p=a?key.q:key.p;for(int s=0;s<N;s++)d[s]=deck[p[s]];auto hh=h;hh.push_back(a);if(hh.size()>3)hh.erase(hh.begin());auto oo=out;oo.push_back(y);walk(key,reader,level+1,d,y,hh,oo,word+char('0'+a)); }
}
int main(int argc,char**argv){N=stoi(argv[1]);dir=argv[2];int limit=argc>3?stoi(argv[3]):-1;array<int,6> p{};iota(p.begin(),p.end(),0);vector<array<int,6>> legal[2];do {for(int a=0;a<2;a++)if(p[0]!=a&&p[1]!=a)legal[a].push_back(p);}while(next_permutation(p.begin(),p.begin()+N));for(auto x:legal[0])for(auto y:legal[1]){int px=parity(x),py=parity(y);keys.push_back({x,y,px==py?px:-1});}int end=limit<0?(int)keys.size():min(limit,(int)keys.size());cerr<<"N="<<N<<" legal="<<legal[0].size()<<","<<legal[1].size()<<" pairs="<<keys.size()<<" used="<<end<<"\n";array<int,6>d{};iota(d.begin(),d.end(),0);for(int i=0;i<end;i++)for(int r=0;r<2;r++)walk(keys[i],r,0,d,-1,{}, {}, "");for(int r=0;r<2;r++)for(int m=0;m<3;m++)for(int l=0;l<=10;l++){ofstream f(dir+"/n"+to_string(N)+"r"+to_string(r)+"m"+to_string(m)+"l"+to_string(l)+".txt");for(auto &e:seen[r][m][l]) f<<(e.first.empty()?"-":e.first)<<" "<<e.second<<"\n";} }
