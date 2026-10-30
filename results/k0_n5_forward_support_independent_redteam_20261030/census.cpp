#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <random>
#include <set>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using P=array<int,5>;
struct Key {int r,s; P a,b;};
vector<P> perms;
vector<Key> keys;
uint64_t code(const Key& k){uint64_t x=k.r+5*k.s,m=25; for(int v:k.a){x+=m*v;m*=5;} for(int v:k.b){x+=m*v;m*=5;} return x;}
int parity(P p){int n=0;for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)n+=p[i]>p[j];return n%2;}
bool legal(P p,int r,int s){return p[r]!=r&&p[s]!=r;}
void init(){P p={0,1,2,3,4};do{perms.push_back(p);}while(next_permutation(p.begin(),p.end())); for(int r=0;r<5;r++)for(int s=0;s<5;s++)if(r!=s)for(auto a:perms)if(legal(a,r,s))for(auto b:perms)if(legal(b,s,r)&&parity(a)==parity(b))keys.push_back({r,s,a,b});assert(keys.size()==51840);}
vector<int> direct(const Key& k,const vector<int>& w){P d={0,1,2,3,4};vector<int> out;for(int c:w){out.push_back(d[c?k.s:k.r]);P e;auto u=c?k.b:k.a;for(int j=0;j<5;j++)e[j]=d[u[j]];d=e;}return out;}
vector<int> inverse(const Key& k,const vector<int>& w){P loc={0,1,2,3,4};vector<int> o;for(int c:w){int site=c?k.s:k.r;int f=0;while(loc[f]!=site)f++;o.push_back(f);auto u=c?k.b:k.a;P inv;for(int j=0;j<5;j++)inv[u[j]]=j;for(int& x:loc)x=inv[x];}return o;}
Key advance_key(const Key& k,int c){auto u=c?k.b:k.a;P inv;for(int i=0;i<5;i++)inv[u[i]]=i;Key q;q.r=u[k.r];q.s=u[k.s];for(int i=0;i<5;i++){q.a[i]=u[k.a[inv[i]]];q.b[i]=u[k.b[inv[i]]];}return q;}
uint64_t packed(const Key& k){uint64_t n=0;int sh=0;auto add=[&](int x){n|=(uint64_t)x<<sh;sh+=3;};add(k.r);add(k.s);for(int x:k.a)add(x);for(int x:k.b)add(x);return n;}
bool decode(const Key& k,const vector<int>& w){P loc={0,1,2,3,4};for(int f:w){int site=loc[f], c;if(site==k.r)c=0;else if(site==k.s)c=1;else return false;auto u=c?k.b:k.a;P inv;for(int j=0;j<5;j++)inv[u[j]]=j;for(int& x:loc)x=inv[x];}return true;}
int support(const vector<int>& w){for(int i=0;i<(int)keys.size();i++)if(decode(keys[i],w))return i;return -1;}
void walk(const Key& k, P d,int depth,int limit,uint64_t kernel,array<int,5> seen,int used,vector<unordered_set<uint64_t>>& sets){sets[depth].insert(kernel);if(depth==limit)return;for(int a=0;a<2;a++){int f=d[a?k.s:k.r], lab=seen[f], n=used;if(lab<0){lab=n++;seen[f]=lab;}P e;auto u=a?k.b:k.a;for(int j=0;j<5;j++)e[j]=d[u[j]];walk(k,e,depth+1,limit,kernel|((uint64_t)lab<<(3*depth)),seen,n,sets);if(lab==used)seen[f]=-1;}}
void kernels(const string& dir,int n,int limit){vector<unordered_set<uint64_t>> sets(limit+1);int num=0;for(auto& k:keys)if(k.r==0&&k.s==1){if(num++==n)break;P d={0,1,2,3,4};array<int,5> seen;seen.fill(-1);walk(k,d,0,limit,0,seen,0,sets);}ofstream out(dir+"/curve.tsv");for(int l=0;l<=limit;l++){vector<uint64_t> v(sets[l].begin(),sets[l].end());sort(v.begin(),v.end());ofstream bin(dir+"/kernels_"+to_string(l)+".bin",ios::binary);bin.write((char*)v.data(),v.size()*8);uint64_t count=0;for(auto z:v){bool seen[5]={};int r=0;for(int j=0;j<l;j++){int d=(z>>(3*j))&7;if(!seen[d])seen[d]=1,r++;}uint64_t w=1;for(int j=0;j<r;j++)w*=5-j;count+=w;}uint64_t den=l?5:1;for(int j=1;j<l;j++)den*=4;out<<l<<'\t'<<v.size()<<'\t'<<count<<'\t'<<den<<'\n';}}
void partition(const string& dir){unordered_map<uint64_t,int> idx;for(int i=0;i<(int)keys.size();i++)idx[code(keys[i])]=i;vector<array<int,2>> nxt(keys.size());for(int i=0;i<(int)keys.size();i++)for(int c=0;c<2;c++)nxt[i][c]=idx.at(code(advance_key(keys[i],c)));vector<int> cl(keys.size());for(int i=0;i<(int)keys.size();i++)cl[i]=5*keys[i].r+keys[i].s;ofstream o(dir+"/partition.tsv");int prev=-1;for(int step=0;step<20;step++){map<array<int,4>,int> m;vector<int> ne(keys.size());for(int i=0;i<(int)keys.size();i++){array<int,4> sig={keys[i].r,keys[i].s,cl[nxt[i][0]],cl[nxt[i][1]]};auto [it,ins]=m.emplace(sig,m.size());ne[i]=it->second;}int n=m.size();o<<step+1<<'\t'<<n<<'\n';cl.swap(ne);if(n==prev){o<<"stable\t"<<n<<'\n';break;}prev=n;}ofstream f(dir+"/classes.tsv");for(int i=0;i<(int)keys.size();i++)f<<packed(keys[i])<<'\t'<<cl[i]<<'\n';}
void test(){for(auto& k:keys)for(int l=0;l<=6;l++)for(int m=0;m<(1<<l);m++){vector<int>w;for(int j=0;j<l;j++)w.push_back((m>>j)&1);if(direct(k,w)!=inverse(k,w))throw runtime_error("engine discrepancy");}cerr<<"all key/word engines agree\n";for(auto& k:keys){assert(legal(k.a,k.r,k.s)&&legal(k.b,k.s,k.r)&&parity(k.a)==parity(k.b));for(int c=0;c<2;c++){Key q=advance_key(k,c);for(int b=0;b<2;b++)assert((c?k.b:k.a)[b?k.s:k.r]==(b?q.s:q.r));}}}
void controls(const string& dir,int trials){sort(keys.begin(),keys.end(),[](auto&x,auto&y){return packed(x)<packed(y);});mt19937 rng(388000000);ofstream out(dir+"/controls.tsv");for(int t=0;t<trials;t++){int ix=rng()%51840;vector<int>w;for(int j=0;j<32;j++)w.push_back(rng()%2);auto c=direct(keys[ix],w);out<<t<<'\t'<<ix<<'\t'<<packed(keys[ix])<<'\t';for(int x:w)out<<x;out<<'\t';for(int x:c)out<<x;out<<'\t'<<(support(c)>=0);for(int j=0;j<32;j++){auto d=c;d[j]=(d[j]+1)%5;out<<'\t'<<(support(d)>=0);}out<<'\n';}}
void witnesses(const string& dir){ifstream f(dir+"/witness_input.txt");ofstream out(dir+"/witness_output.tsv");string s;while(f>>s){vector<int> w;for(char c:s)w.push_back(c-'0');out<<s<<"\t"<<support(w)<<"\n";}}
int main(int argc,char**argv){try{init();string op=argv[1],dir=argv[2];if(op=="test")test();else if(op=="partition")partition(dir);else if(op=="curve")kernels(dir,stoi(argv[3]),stoi(argv[4]));else if(op=="controls")controls(dir,argc>3?stoi(argv[3]):64);else if(op=="witnesses")witnesses(dir);else throw runtime_error("unknown");}catch(exception&e){cerr<<e.what()<<'\n';return 1;}}
