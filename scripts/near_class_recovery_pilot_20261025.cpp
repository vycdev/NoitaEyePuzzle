// Complete small-key synthetic search. Never reads Eye data.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using Perm=array<int,6>;
const Perm ID={0,1,2,3,4,5};
struct Key{Perm d,s;array<int,3> r;array<Perm,3> t,u;};
struct Trie{array<int,3> next={-1,-1,-1};int leaf=-1;};
struct Survivor{long double weight=0;int representations=0,source=-1;};
mt19937 rng;
Perm shuffled(){Perm p=ID;shuffle(p.begin(),p.end(),rng);return p;}
bool baselegal(Perm s,array<int,3> r){for(int p:r)for(int q:r)if(s[p]==q)return false;return true;}
bool legal(Perm s,Perm t,array<int,3> r,int a){for(int p:r)if(s[t[p]]==r[a])return false;return true;}
void actions(Key& k){for(int a=0;a<3;a++)for(int p=0;p<6;p++)k.u[a][p]=k.s[k.t[a][p]];}
Key plant(){Key k;k.d=shuffled();auto rr=shuffled();copy_n(rr.begin(),3,k.r.begin());do{k.s=shuffled();}while(!baselegal(k.s,k.r));for(int a=0;a<3;a++){bool on=uniform_int_distribution<int>(0,1)(rng);do{k.t[a]=ID;if(on){auto v=shuffled();swap(k.t[a][v[0]],k.t[a][v[1]]);}}while(!legal(k.s,k.t[a],k.r,a));}actions(k);return k;}
Key canonical(Key k){Key z=k;z.d=ID;Perm inv;for(int p=0;p<6;p++)inv[k.d[p]]=p;for(int a=0;a<3;a++){z.r[a]=k.d[k.r[a]];for(int p=0;p<6;p++)z.u[a][p]=k.d[k.u[a][inv[p]]];}for(int p=0;p<6;p++)z.s[p]=k.d[k.s[inv[p]]];return z;}
string fingerprint(Key k){ostringstream s;for(int a:k.r)s<<a;for(auto u:k.u)for(int v:u)s<<v;return s.str();}
vector<vector<int>> encode(Key k,vector<vector<int>> const& p){vector<vector<int>> ct;for(auto pt:p){Perm d=k.d,z;vector<int> out;for(int a:pt){out.push_back(d[k.r[a]]);for(int j=0;j<6;j++)z[j]=d[k.u[a][j]];d=z;}ct.push_back(out);}return ct;}
int main(int argc,char**argv){
 if(argc!=5)return 2;
 if(chrono::system_clock::to_time_t(chrono::system_clock::now())>=1792960920)return 8;
 if(ifstream(argv[2]).good()||ifstream(string(argv[2])+".plant.txt").good()||ifstream(string(argv[2])+".audit.json").good())return 7;
 ifstream input(argv[1]);int n,a,M,J;input>>n>>a>>M>>J;if(n!=6||a!=3||M!=64||J!=9)return 3;vector<int>L(J);for(auto &l:L)input>>l;
 vector<vector<vector<int>>> texts(M,vector<vector<int>>(J));vector<Trie>trie(1);
 for(int m=0;m<M;m++){int node=0;for(int j=0;j<J;j++){texts[m][j].resize(L[j]);for(auto &v:texts[m][j]){input>>v;if(v<0||v>=3)return 4;int dest=trie[node].next[v];if(dest<0){dest=(int)trie.size();trie[node].next[v]=dest;trie.emplace_back();}node=dest;}}trie[node].leaf=m;}
 rng.seed(stoul(argv[3]));int hidden=uniform_int_distribution<int>(0,M-1)(rng);Key original=plant(),truth=canonical(original);auto ct=encode(original,texts[hidden]);if(ct!=encode(truth,texts[hidden]))return 5;
 auto start=chrono::steady_clock::now();auto expired=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count()>120||chrono::system_clock::to_time_t(chrono::system_clock::now())>=1792960920;}; // 2026-10-25 20:42 UTC
 uint64_t tuples=0,readbanks=0,bases=0,decoded=0,passed=0;bool capped=false;map<string,Survivor>survivors;Perm s=ID;Key k;k.d=ID;
 for(int x=0;x<6&&!capped;x++)for(int y=0;y<6&&!capped;y++)for(int z=0;z<6&&!capped;z++){if(x==y||x==z||y==z)continue;k.r={x,y,z};readbanks++;s=ID;do{if(!baselegal(s,k.r))continue;k.s=s;bases++;if(expired()){capped=true;break;}array<vector<Perm>,3>opts;for(int aa=0;aa<3;aa++){opts[aa].push_back(ID);for(int p=0;p<6;p++)for(int q=p+1;q<6;q++){Perm t=ID;swap(t[p],t[q]);if(legal(s,t,k.r,aa))opts[aa].push_back(t);}if(opts[aa].size()!=13)return 6;}
  for(auto t0:opts[0])for(auto t1:opts[1])for(auto t2:opts[2]){tuples++;k.t={t0,t1,t2};actions(k);int node=0;bool ok=true;for(int j=0;j<J&&ok;j++){Perm d=ID,next;for(int v:ct[j]){int aa=-1;for(int b=0;b<3;b++)if(d[k.r[b]]==v)aa=b;decoded++;if(aa<0||trie[node].next[aa]<0){ok=false;break;}node=trie[node].next[aa];for(int p=0;p<6;p++)next[p]=d[k.u[aa][p]];d=next;}}if(ok&&trie[node].leaf>=0){passed++;auto fp=fingerprint(k);auto &sv=survivors[fp];int active=(t0!=ID)+(t1!=ID)+(t2!=ID);sv.weight+=powl(12.L,-active);sv.representations++;sv.source=trie[node].leaf;}}
 }while(next_permutation(s.begin(),s.end()));}
 double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();string chosen;long double best=-1;for(auto const&[fp,sv]:survivors)if(sv.weight>best){chosen=fp;best=sv.weight;}auto truefp=fingerprint(truth);bool included=survivors.count(truefp),success=chosen==truefp;int truthReps=included?survivors[truefp].representations:0;
 ofstream out(argv[2]);out<<"{\"status\":\""<<(capped?"CAPPED":"COMPLETE")<<"\",\"language\":\""<<argv[4]<<"\",\"cards\":6,\"alphabet\":3,\"prior_candidates\":64,\"messages\":9,\"ciphertext_symbols\":"<<accumulate(L.begin(),L.end(),0)<<",\"trie_nodes\":"<<trie.size()<<",\"read_banks\":"<<readbanks<<",\"legal_bases\":"<<bases<<",\"tuple_trials\":"<<tuples<<",\"decoded_symbols\":"<<decoded<<",\"consistent_tuple_representations\":"<<passed<<",\"distinct_action_keys_up_to_slot_gauge\":"<<survivors.size()<<",\"truth_present\":"<<(included?"true":"false")<<",\"map_equivalent_key_recovered\":"<<(success?"true":"false")<<",\"truth_factorizations\":"<<truthReps<<",\"elapsed_s\":"<<elapsed<<",\"original_slot_key_recovered\":false,\"original_key_gate_credit\":0}"<<endl;
 cout<<"{\"language\":\""<<argv[4]<<"\",\"tuples\":"<<tuples<<",\"surviving_keys\":"<<survivors.size()<<",\"equivalent_success\":"<<(success?"true":"false")<<",\"elapsed_s\":"<<elapsed<<"}"<<endl;
 string op=string(argv[2])+".plant.txt";ofstream audit(op);audit<<"Hidden source index "<<hidden<<"\nOriginal D ";for(int v:original.d)audit<<v<<' ';audit<<"\nCanonical action key "<<truefp<<"\nChosen "<<chosen<<"\n";
 // Audit-only addition after the original two pilots: enable independent replay.
 ofstream aj(string(argv[2])+".audit.json");auto arr=[&](auto const&v){aj<<'[';bool first=true;for(auto x:v){if(!first)aj<<',';first=false;aj<<x;}aj<<']';};
 aj<<"{\"seed\":"<<argv[3]<<",\"hidden_source_index\":"<<hidden<<",\"deck\":";arr(original.d);aj<<",\"S\":";arr(original.s);aj<<",\"read\":";arr(original.r);aj<<",\"T\":[";for(int aa=0;aa<3;aa++){if(aa)aj<<',';arr(original.t[aa]);}aj<<"],\"actions\":[";for(int aa=0;aa<3;aa++){if(aa)aj<<',';arr(original.u[aa]);}aj<<"],\"ciphertext\":[";for(int j=0;j<J;j++){if(j)aj<<',';arr(ct[j]);}aj<<"],\"canonical_fingerprint\":\""<<truefp<<"\",\"chosen_fingerprint\":\""<<chosen<<"\"}"<<endl;
 return 0;
}
