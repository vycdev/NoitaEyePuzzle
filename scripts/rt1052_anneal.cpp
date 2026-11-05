// Independent A4 Noita puzzle annealer, implemented from the written card law.
// No historical solver source, action tables, plaintext files or answer paths.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
using Tick=chrono::steady_clock;
int N,A,B; double cap; long long limit; unsigned seed; vector<vector<int>> dom,ct,crib;
vector<int> given,readers;vector<vector<int>> pull,transport;vector<float> lm;size_t offsets[6];
Tick::time_point began; long long evaluations=0,keys=0;int roots=0,best_depth=0;double best_fit=-1e100;
double elapsed(){return chrono::duration<double>(Tick::now()-began).count();}
int mod(int x,int n){return(x%n+n)%n;}
void actions(int x,int k){
 vector<int> bank,other,H(N,-1),inverse(N),rotation(N);readers.clear();
 for(int a=0;a<A;a++){readers.push_back(A<=27&&3*(A-1)<N?3*a:N*a/A);bank.push_back(2*a);H[readers.back()]=2*((a+k)%A);}
 for(int p=0;p<N;p++)if(find(bank.begin(),bank.end(),p)==bank.end())other.push_back(p);
 vector<int> unused;for(int p=0;p<N;p++)if(find(H.begin(),H.end(),p)==H.end())unused.push_back(p);
 int t=0;for(int p=0;p<N;p++)if(H[p]<0)H[p]=unused[t++];for(int p=0;p<N;p++)inverse[H[p]]=p;
 pull.assign(A,vector<int>(N));transport=pull;
 for(int a=0;a<A;a++){
  iota(rotation.begin(),rotation.end(),0);int b=(a+k)%A;
  if(b)for(int g=0;g<2;g++){const auto&v=g?other:bank;int shift=g?3*b+x:b+x;for(int j=0;j<(int)v.size();j++)rotation[v[j]]=v[(j+shift)%v.size()];}
  for(int p=0;p<N;p++){pull[a][p]=inverse[rotation[(H[p]+1)%N]];transport[a][pull[a][p]]=p;}
 }
}
// Complete all compulsory crib/name implications without a guessed free name.
bool fixedpoint(vector<int>&q){
 vector<int> owner(N,-1);for(int y=0;y<N;y++)if(q[y]>=0){if(q[y]>=N||owner[q[y]]>=0)return false;owner[q[y]]=y;}
 bool changed=true;
 while(changed){changed=false;
  for(int j=B-1;j>=0;j--){vector<int>d(N);iota(d.begin(),d.end(),0);
   for(int i=0;i<(int)ct[j].size();i++){
    int y=ct[j][i],a=-1;
    if(i<(int)crib[j].size()){
     a=crib[j][i];int origin=d[readers[a]];
     if(q[y]<0){if(owner[origin]>=0)return false;q[y]=origin;owner[origin]=y;changed=true;}
     else if(q[y]!=origin)return false;
    }else if(q[y]<0)break;
    else{for(int z=0;z<A;z++)if(d[readers[z]]==q[y]){a=z;break;}if(a<0)return false;}
    vector<int>next(N);for(int p=0;p<N;p++)next[p]=d[pull[a][p]];d.swap(next);
   }
  }
 }
 return true;
}
struct Score{int depth=0;double logp=0;bool complete=true;vector<vector<int>> text;double value()const{return 6*depth+logp;}};
Score evaluate(const vector<int>&q,bool retain=false){
 evaluations++;Score s;
 for(int j=0;j<B;j++){
  vector<int> position(N);iota(position.begin(),position.end(),0); // origin -> current chart site
  unsigned context=0;int clen=0;vector<int>row;
  for(int i=0;i<(int)ct[j].size();i++){
   int site=position[q[ct[j][i]]],a=-1;
   for(int z=0;z<A;z++)if(readers[z]==site){a=z;break;}
   if(a<0||(i<(int)crib[j].size()&&a!=crib[j][i])){s.complete=false;break;}
   s.depth++;if(retain)row.push_back(a);
   if(!lm.empty())s.logp+=lm[offsets[clen+1]+context*A+a];
   context=context*A+a;if(clen<4)clen++;else context%=unsigned(pow(A,4));
   for(int p=0;p<N;p++)position[p]=transport[a][position[p]];
  }
  if(retain)s.text.push_back(row);
 }
 best_depth=max(best_depth,s.depth);best_fit=max(best_fit,s.value());return s;
}
// Acceptance reconstructs the exact glyph stream independently of the score.
bool exact_reencrypt(const vector<int>&q,const vector<vector<int>>&text){
 if((int)q.size()!=N)return false;vector<int>sorted=q;sort(sorted.begin(),sorted.end());for(int i=0;i<N;i++)if(sorted[i]!=i)return false;
 if((int)text.size()!=B)return false;
 for(int j=0;j<B;j++){
  if(text[j].size()!=ct[j].size())return false;vector<int>d(N);iota(d.begin(),d.end(),0);
  for(int i=0;i<(int)text[j].size();i++){
   int a=text[j][i];if(a<0||a>=A||d[readers[a]]!=q[ct[j][i]])return false;
   if(i<(int)crib[j].size()&&a!=crib[j][i])return false;
   vector<int>next(N);for(int p=0;p<N;p++)next[p]=d[pull[a][p]];d.swap(next);
  }
 }return true;
}
bool emit(int x,int k,const vector<int>&q){
 auto s=evaluate(q,true);if(!s.complete||!exact_reencrypt(q,s.text))return false;
 keys++;cout<<"{\"type\":\"witness\",\"keyword\":["<<x<<","<<k<<",0,0],\"seconds_at_emit\":"<<setprecision(12)<<elapsed()<<",\"evaluations\":"<<evaluations<<",\"q\":[";
 for(int i=0;i<N;i++)cout<<(i?",":"")<<q[i];cout<<"],\"text\":[";
 for(int j=0;j<B;j++){cout<<(j?",":"")<<"[";for(int i=0;i<(int)s.text[j].size();i++)cout<<(i?",":"")<<s.text[j][i];cout<<"]";}cout<<"]}"<<endl;return true;
}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 int ignored,arm,profile;cin>>N>>A>>B>>cap>>limit>>ignored>>arm>>seed>>profile;
 if(!cin||N<3||N>83||A*2>N)return 2;
 dom.resize(4);for(auto&d:dom){int m;cin>>m;d.resize(m);for(int&v:d)cin>>v;}
 given.resize(N);for(int&v:given)cin>>v;ct.resize(B);crib.resize(B);
 for(int j=0;j<B;j++){int n,c;cin>>n>>c;ct[j].resize(n);crib[j].resize(c);for(int&v:ct[j])cin>>v;for(int&v:crib[j])cin>>v;}
 if(!cin)return 3;string extra;if(cin>>extra)return 4;
 if(argc>1&&string(argv[1])!="-"){ifstream f(argv[1],ios::binary|ios::ate);size_t bytes=f.tellg();f.seekg(0);lm.resize(bytes/4);f.read((char*)lm.data(),bytes);if(!f)return 5;}
 size_t cursor=0,power=1;for(int n=1;n<=5;n++){offsets[n]=cursor;power*=A;cursor+=power;}
 if(!lm.empty()&&lm.size()!=cursor)return 6;
 bool exhaustive=argc>2&&string(argv[2])=="enum";mt19937_64 rng(seed);began=Tick::now();
 struct Root{int x,k;vector<int>q;};vector<Root>rr;
 for(int x:dom[0])for(int k:dom[1]){actions(x,k);auto q=given;if(fixedpoint(q))rr.push_back({x,k,q});}
 roots=rr.size();
 for(size_t r=0;r<rr.size()&&elapsed()<cap;r++){
  auto&root=rr[r];actions(root.x,root.k);vector<int>free,sites;
  for(int y=0;y<N;y++)if(root.q[y]<0)free.push_back(y);
  for(int p=0;p<N;p++)if(find(root.q.begin(),root.q.end(),p)==root.q.end())sites.push_back(p);
  auto q=root.q;auto fill=[&](){shuffle(sites.begin(),sites.end(),rng);for(size_t i=0;i<free.size();i++)q[free[i]]=sites[i];};
  if(exhaustive){sort(sites.begin(),sites.end());do{for(size_t i=0;i<free.size();i++)q[free[i]]=sites[i];emit(root.x,root.k,q);}while(next_permutation(sites.begin(),sites.end())&&elapsed()<cap&&keys<limit);}
  else{
   fill();auto current=evaluate(q);long long local=0;double until=elapsed()+(cap-elapsed())/(rr.size()-r);
   if(current.complete)emit(root.x,root.k,q);
   while(keys<limit&&free.size()>1&&elapsed()<until){
    if(local&&local%100000==0){fill();current=evaluate(q);}
    size_t i=rng()%free.size(),j=rng()%(free.size()-1);if(j>=i)j++;
    swap(q[free[i]],q[free[j]]);auto trial=evaluate(q);
    if(trial.complete){emit(root.x,root.k,q);break;}
    double temperature=8*pow(.4/8,double(local%20000)/20000);
    double delta=trial.value()-current.value();
    if(delta>=0||generate_canonical<double,53>(rng)<exp(delta/temperature))current=trial;
    else swap(q[free[i]],q[free[j]]);
    local++;
   }
  }
  if(keys>=limit)break;
 }
 cout<<"{\"type\":\"summary\",\"status\":\""<<(keys?"KEY":rr.empty()?"EMPTY":exhaustive&&elapsed()<cap?"EMPTY":"UNKNOWN")<<"\",\"keys\":"<<keys<<",\"roots\":"<<roots<<",\"evaluations\":"<<evaluations<<",\"best_depth\":"<<best_depth<<",\"best_fitness\":"<<best_fit<<",\"seconds\":"<<elapsed()<<"}"<<endl;
}
