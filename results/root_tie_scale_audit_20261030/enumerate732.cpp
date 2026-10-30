// Step613: exact action enumeration with partial-action ciphertext-trie pruning.
// No source or language assumptions; every legal tuple has one search path.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
struct Action {array<int,9>u;int cat,x,y;};
struct Value {uint64_t count=0;string witness;};
struct Node {int card=-1;vector<int>children;};
string join(const int*p,int n){string out;for(int i=0;i<n;i++){if(i)out+=',';out+=to_string(p[i]);}return out;}
struct Search {
 int n,L,A=3,reads[5],k;array<int,9>s;vector<Node>nodes;vector<vector<int>>paths;
 Action dom[5][36];int sizes[5];const Action*chosen[5]={};
 vector<int>letters;map<pair<int,string>,Value>table;
 uint64_t partial_checks=0,full_checks=0,complete=0,branches=0;
 bool check(int node,const array<int,9>&deck,int mask,int pending[5]){
  for(int child:nodes[node].children){
   int c=nodes[child].card;int a=0;while(a<A&&deck[reads[a]]!=c)++a;
   if(a==A)return false;letters[child]=a;
   if(nodes[child].children.empty())continue;
   if(!(mask&(1<<a))){++pending[a];continue;}
   array<int,9>next;const auto &u=chosen[a]->u;
   for(int i=0;i<n;i++)next[i]=deck[u[i]];
   if(!check(child,next,mask,pending))return false;
  }
  return true;
 }
 void emit(){
  ++complete;string pt;pt.reserve(L);
  for(const auto &path:paths)for(int node:path)pt.push_back(char('0'+letters[node]));
  int names[5]={-1,-1,-1,-1,-1},used=0;for(char &c:pt){int a=c-'0';if(names[a]<0)names[a]=used++;c=char('0'+names[a]);}
  int nf=0,ng=0;for(int a=0;a<A;a++){nf+=chosen[a]->cat==0;ng+=chosen[a]->cat==1;}
  auto &v=table[{k*100+nf*10+ng,pt}];
  if(v.count++==0){
   for(int a=0;a<A;a++)if(names[a]<0)names[a]=used++;
   int rr[5],pp[10];for(int a=0;a<A;a++){rr[names[a]]=reads[a];pp[2*names[a]]=chosen[a]->x;pp[2*names[a]+1]=chosen[a]->y;}
   v.witness=join(s.data(),n)+"\t"+join(rr,A)+"\t"+join(pp,2*A);
  }
 }
 void visit(int mask){
  ++partial_checks;if(mask==((1<<A)-1))++full_checks;
  array<int,9>deck;for(int i=0;i<n;i++)deck[i]=i;int pending[5]={0,0,0};
  if(!check(0,deck,mask,pending))return;
  if(mask==((1<<A)-1)){emit();return;}
  int best=-1;
  // Prefer a frontier action with a smaller domain, then more blocked branches.
  for(int a=0;a<A;a++)if(!(mask&(1<<a))&&pending[a]){
   if(best<0||sizes[a]<sizes[best]||(sizes[a]==sizes[best]&&pending[a]>pending[best]))best=a;
  }
  if(best<0)for(int a=0;a<A;a++)if(!(mask&(1<<a))){best=a;break;}
  for(int i=0;i<sizes[best];i++){++branches;chosen[best]=&dom[best][i];visit(mask|(1<<best));}
 }
};
int main(int argc,char**argv){
 if(argc<3)return 2;ifstream in(argv[1]);ofstream out(argv[2]);Search z;in>>z.n;int n=z.n;z.A=argc>4?stoi(argv[4]):3;int A=z.A;if((n!=5&&n!=7&&n!=9)||A<3||A>5)return 2;
 vector<vector<int>>ct(9);z.L=0;z.nodes.push_back(Node{});
 for(auto &b:ct){int len;in>>len;if(len<=0)return 3;b.resize(len);for(int &c:b){in>>c;if(c<0||c>=n)return 3;}z.L+=len;}
 if(ct[0][0]!=0)return 3;
 for(auto &b:ct){int at=0;vector<int>path;for(int c:b){int found=-1;for(int child:z.nodes[at].children)if(z.nodes[child].card==c)found=child;
  if(found<0){found=z.nodes.size();z.nodes.push_back(Node{c,{}});z.nodes[at].children.push_back(found);}at=found;path.push_back(at);}z.paths.push_back(path);}
 z.letters.resize(z.nodes.size());auto start=chrono::steady_clock::now();double cap=argc>3?stod(argv[3]):1e100;bool capped=false;
 uint64_t combos=0,blocks=0,opening=0,viable_blocks=0;
 int px[36],py[36],P=0;for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){px[P]=x;py[P++]=y;}
 uint64_t all=(1ULL<<P)-1;
 vector<vector<int>> reader_sets;vector<int>tmp{0};
 auto build=[&](auto&&self,int at)->void{if(tmp.size()==A){reader_sets.push_back(tmp);return;}for(int v=at;v<n;v++){tmp.push_back(v);self(self,v+1);tmp.pop_back();}};build(build,1);
 for(auto rr:reader_sets){
  for(int a=0;a<A;a++)z.reads[a]=rr[a];bool inside[9]={};for(int a=0;a<A;a++)inside[z.reads[a]]=true;
  uint64_t legal[9]={};for(int pre=0;pre<n;pre++)for(int p=0;p<P;p++){
   int dest=pre==px[p]?py[p]:pre==py[p]?px[p]:pre;if(!inside[dest])legal[pre]|=1ULL<<p;
  }
  bool first_ok=true;for(auto &b:ct)if(!inside[b[0]])first_ok=false;
  for(int i=0;i<n;i++)z.s[i]=i;
  do{
   if((blocks&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;goto done;}
   ++blocks;array<int,9>inv;for(int i=0;i<n;i++)inv[z.s[i]]=i;
   int pre[5];for(int a=0;a<A;a++)pre[a]=inv[z.reads[a]];
   uint64_t product=1;for(int a=0;a<A;a++)product*=__builtin_popcountll(legal[pre[a]]);combos+=product;
   if(!first_ok)continue;
   uint64_t masks[5];for(int a=0;a<A;a++)masks[a]=legal[pre[a]];
   for(int a=0;a<A;a++)for(auto &b:ct)if(b.size()>1&&b[0]==z.reads[a])masks[a]&=all^legal[inv[b[1]]];
   product=1;for(int a=0;a<A;a++)product*=__builtin_popcountll(masks[a]);opening+=product;if(!product)continue;++viable_blocks;
   z.k=0;for(int a=0;a<A;a++)z.k+=!inside[pre[a]];
   for(int a=0;a<A;a++){
    z.sizes[a]=0;uint64_t mask=masks[a];while(mask){int p=__builtin_ctzll(mask);mask&=mask-1;int x=px[p],y=py[p];
     Action &u=z.dom[a][z.sizes[a]++];u.u=z.s;swap(u.u[x],u.u[y]);u.x=x;u.y=y;
     u.cat=inside[pre[a]]?-1:(inside[x]&&inside[y]?0:(!inside[x]&&!inside[y]?1:2));
    }
   }
   z.visit(0);
  }while(next_permutation(z.s.begin(),z.s.begin()+n));
 }
 done:
 for(auto &[key,v]:z.table)out<<key.first<<'\t'<<key.second<<'\t'<<v.count<<'\t'<<v.witness<<'\n';
 cerr<<"{\"N\":"<<n<<",\"key_combinations_containing_first_label\":"<<combos<<",\"blocks\":"<<blocks<<",\"capped\":"<<(capped?"true":"false")<<",\"after_opening_filter\":"<<opening<<",\"viable_blocks\":"<<viable_blocks<<",\"partial_checks\":"<<z.partial_checks<<",\"full_checks\":"<<z.full_checks<<",\"branches\":"<<z.branches<<",\"complete_keys\":"<<z.complete<<",\"coefficient_cells\":"<<z.table.size()<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
