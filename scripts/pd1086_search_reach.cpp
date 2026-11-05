// Exact synthetic Noita parity-port deck decoder. Public actions, free glyph names.
// Branch on action class; postpone source letters to an injective position matching.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;using Bits=__uint128_t;
int N,A,K;bool unknownMap;vector<int>bank,fixedClass;vector<vector<int>>U,ct;
struct Node{int glyph=-1,depth=0,multiplicity=0;map<int,int>children;};vector<Node>trie(1);
struct Ready{int node;array<uint8_t,83>P;};
struct Constraint{int glyph,cl;array<uint8_t,27>sites;};
struct State{vector<Bits>d;vector<uint8_t>h;vector<Ready>ready;vector<Constraint>cons;int done=0;};
int pop(Bits b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));}
int low(Bits b){return (uint64_t)b?__builtin_ctzll((uint64_t)b):64+__builtin_ctzll((uint64_t)(b>>64));}
int main(int argc,char**argv){double cap=atof(argv[1]);int limit=atoi(argv[2]);cin>>N>>A>>K>>unknownMap;bank.resize(A);fixedClass.resize(A);for(int&x:bank)cin>>x;for(int&x:fixedClass)cin>>x;U.assign(K,vector<int>(N));for(auto&r:U)for(int&x:r)cin>>x;
 int B;cin>>B;ct.resize(B);vector<bool>observed(N);vector<int>frequency(N);for(auto&r:ct){int l;cin>>l;r.resize(l);int node=0;for(int&g:r){cin>>g;observed[g]=true;frequency[g]++;auto it=trie[node].children.find(g);if(it==trie[node].children.end()){int next=trie.size(),depth=trie[node].depth+1;trie[node].children[g]=next;trie.push_back(Node{g,depth,0,{}});node=next;}else node=it->second;trie[node].multiplicity++;}}
 // Optional supplied initial positions and class map are puzzle control rungs.
 int supplied;cin>>supplied;vector<int>given(N,-1);if(supplied)for(int&x:given)cin>>x;
 auto start=chrono::steady_clock::now();bool timed=false,overflow=false;uint64_t nodes=0,leaves=0,matchings=0,prunes=0,forced=0;int maxdone=0,maxsingle=0,maxdepth=0;vector<string>solutions;set<vector<int>>seen;vector<int>labels;for(int g=0;g<N;g++)if(observed[g])labels.push_back(g);
 auto expired=[&](){if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap)timed=true;return timed||overflow;};
 auto hall=[&](const vector<Bits>&d){vector<int>owner(N,-1),order=labels;sort(order.begin(),order.end(),[&](int a,int b){return pop(d[a])<pop(d[b]);});function<bool(int,vector<bool>&)>aug=[&](int g,vector<bool>&v){for(Bits b=d[g];b;b&=b-1){int x=low(b);if(v[x])continue;v[x]=true;if(owner[x]<0||aug(owner[x],v)){owner[x]=g;return true;}}return false;};for(int g:order){vector<bool>v(N);if(!aug(g,v))return false;}return true;};
 auto alldiff=[&](vector<Bits>&d){bool changed=true;while(changed){changed=false;Bits used=0;for(int g:labels){if(!d[g])return false;if(pop(d[g])==1){if(used&d[g])return false;used|=d[g];}}for(int g:labels)if(pop(d[g])>1){Bits nd=d[g]&~used;if(!nd)return false;if(nd!=d[g]){d[g]=nd;changed=true;}}}return true;};
 auto supports=[&](const State&s,const Ready&r,int cl){Bits b=0;for(int a=0;a<A;a++)if(s.h[a]&(1<<cl))b|=Bits(1)<<r.P[bank[a]];return b;};
 auto apply=[&](State&s,int ri,int cl){Ready r=s.ready[ri];int g=trie[r.node].glyph;Bits b=supports(s,r,cl);s.d[g]&=b;if(!s.d[g])return false;
  if(unknownMap){Constraint c;c.glyph=g;c.cl=cl;for(int a=0;a<A;a++)c.sites[a]=r.P[bank[a]];s.cons.push_back(c);}
  s.ready.erase(s.ready.begin()+ri);s.done++;if(!trie[r.node].children.empty()){array<uint8_t,83>np;for(int x=0;x<N;x++)np[x]=r.P[U[cl][x]];for(auto[g,ch]:trie[r.node].children)s.ready.push_back(Ready{ch,np});}return true;};
 function<bool(State&)>propagate=[&](State&s){bool again=true;while(again){again=false;if(!alldiff(s.d))return false;
   if(unknownMap){for(auto&c:s.cons){Bits nd=0;int sole=-1,count=0;for(int a=0;a<A;a++)if((s.h[a]&(1<<c.cl))&&(s.d[c.glyph]&(Bits(1)<<c.sites[a]))){nd|=Bits(1)<<c.sites[a];sole=a;count++;}if(!nd)return false;if(nd!=s.d[c.glyph]){s.d[c.glyph]=nd;again=true;}if(count==1&&s.h[sole]!=(1<<c.cl)){s.h[sole]=1<<c.cl;again=true;}}}
   for(int ri=0;ri<(int)s.ready.size();ri++){auto&r=s.ready[ri];int g=trie[r.node].glyph;Bits allowed=0;int mask=0;for(int cl=0;cl<K;cl++){Bits b=supports(s,r,cl)&s.d[g];if(b){mask|=1<<cl;allowed|=b;}}if(!allowed)return false;if(s.d[g]!=allowed){s.d[g]=allowed;again=true;}
    if(trie[r.node].children.empty()){
     // Last update is unobserved. Keep union of source ports, no action branch.
     s.ready.erase(s.ready.begin()+ri);s.done++;again=true;break;
    }
    if(__builtin_popcount((unsigned)mask)==1){int cl=__builtin_ctz((unsigned)mask);if(!apply(s,ri,cl))return false;forced++;again=true;break;}
   }
  }return true;};
 auto save=[&](const State&s,const vector<int>&pos){matchings++;vector<int>sigma(N,-1),h(A);for(int a=0;a<A;a++)h[a]=low(s.h[a]);for(int g:labels)sigma[pos[g]]=g;vector<int>unused;for(int g=0;g<N;g++)if(!observed[g])unused.push_back(g);int z=0;for(int x=0;x<N;x++)if(sigma[x]<0)sigma[x]=unused[z++];
  vector<vector<int>>pt;vector<int>flat;vector<int>required(A,-1);
  // Decode from positions while deriving all used H27 bits from constraints.
  if(unknownMap)for(auto&c:s.cons){int found=-1;for(int a=0;a<A;a++)if(c.sites[a]==pos[c.glyph])found=a;if(found<0||(required[found]>=0&&required[found]!=c.cl))return;required[found]=c.cl;h[found]=c.cl;}
  for(auto&row:ct){vector<int>D=sigma,pr;for(int g:row){int a=-1;for(int j=0;j<A;j++)if(D[bank[j]]==g){a=j;break;}if(a<0)return;pr.push_back(a);flat.push_back(a);vector<int>nd(N);for(int x=0;x<N;x++)nd[x]=D[U[h[a]][x]];D=move(nd);}pt.push_back(move(pr));}
  if(!seen.insert(flat).second)return;if((int)solutions.size()>=limit){overflow=true;return;}
  string out="{\"naming\":[";for(int x=0;x<N;x++){if(x)out+=",";out+=to_string(sigma[x]);}out+="],\"classmap\":[";for(int a=0;a<A;a++){if(a)out+=",";out+=to_string(h[a]);}out+="],\"text\":[";for(int b=0;b<B;b++){if(b)out+=",";out+="[";for(int t=0;t<(int)pt[b].size();t++){if(t)out+=",";out+=to_string(pt[b][t]);}out+="]";}out+="]}";solutions.push_back(move(out));};
 function<void(State,vector<int>)>finish=[&](State s,vector<int>pos){if(expired())return;if(!alldiff(s.d))return;int v=-1,best=N+1;for(int g:labels){int k=pop(s.d[g]);if(k>1&&k<best){best=k;v=g;}}if(v<0){for(int g:labels)pos[g]=low(s.d[g]);save(s,pos);return;}for(Bits b=s.d[v];b&&!expired();b&=b-1){auto ns=s;ns.d[v]=Bits(1)<<low(b);finish(move(ns),pos);}};
 function<void(State)>dfs=[&](State s){nodes++;if((nodes&255)==0&&expired())return;if(!propagate(s)){prunes++;return;}maxdone=max(maxdone,s.done);int single=0;for(int g:labels)single+=pop(s.d[g])==1;maxsingle=max(maxsingle,single);if(s.ready.empty()){leaves++;finish(move(s),vector<int>(N,-1));return;}if(nodes%128==0&&!hall(s.d)){prunes++;return;}
  int ri=-1,best=K+1,tie=-1;for(int i=0;i<(int)s.ready.size();i++){auto&r=s.ready[i];int g=trie[r.node].glyph,count=0;for(int cl=0;cl<K;cl++)if(supports(s,r,cl)&s.d[g])count++;int score=1000*frequency[g]+trie[r.node].depth;if(count<best||(count==best&&score>tie)){ri=i;best=count;tie=score;}}
  Ready r=s.ready[ri];maxdepth=max(maxdepth,trie[r.node].depth);for(int cl=0;cl<K&&!timed&&!overflow;cl++)if(supports(s,r,cl)&s.d[trie[r.node].glyph]){auto ns=s;if(apply(ns,ri,cl))dfs(move(ns));}
 };

 // Universal per-site reachability over ALL action histories. This is a
 // relaxation: no future source or repeated-glyph consistency is assumed.
 // R_l(x) = union_c R_(l-1)(U_c(x)); P(prefix)(R_l(bank)) contains every
 // possible later emitted position. Intersection commutes with P, so all
 // occurrences of one glyph in a ready subtree can be folded in advance.
 int maxLength=0;for(auto&r:ct)maxLength=max(maxLength,(int)r.size());
 vector<vector<Bits>> reach(maxLength+1,vector<Bits>(N));
 for(int x=0;x<N;x++)reach[0][x]=Bits(1)<<x;
 for(int t=1;t<=maxLength;t++)for(int x=0;x<N;x++)for(int cl=0;cl<K;cl++)reach[t][x]|=reach[t-1][U[cl][x]];
 vector<Bits>ports(maxLength+1);for(int t=0;t<=maxLength;t++)for(int a=0;a<A;a++)ports[t]|=reach[t][bank[a]];
 vector<vector<pair<int,Bits>>> future(trie.size());
 for(int root=1;root<(int)trie.size();root++){
  vector<Bits>allowed(N,(Bits(1)<<N)-1);vector<bool>seenGlyph(N);
  function<void(int)>visit=[&](int node){int g=trie[node].glyph,delta=trie[node].depth-trie[root].depth;allowed[g]&=ports[delta];seenGlyph[g]=true;for(auto [y,ch]:trie[node].children)visit(ch);};visit(root);
  for(int g=0;g<N;g++)if(seenGlyph[g])future[root].push_back({g,allowed[g]});
 }
 auto simplePropagate=propagate;
 propagate=[&](State&s){bool change=true;while(change){change=false;for(auto&r:s.ready)for(auto[g,mask]:future[r.node]){Bits transformed=0;for(Bits z=mask;z;z&=z-1)transformed|=Bits(1)<<r.P[low(z)];Bits nd=s.d[g]&transformed;if(!nd)return false;if(nd!=s.d[g]){s.d[g]=nd;change=true;}}
  int previous=s.done;if(!simplePropagate(s))return false;if(s.done!=previous)change=true;
 }return true;};
 State initial;initial.d.assign(N,(Bits(1)<<N)-1);initial.h.resize(A);for(int a=0;a<A;a++)initial.h[a]=unknownMap?(1<<K)-1:1<<fixedClass[a];if(supplied)for(int g:labels)initial.d[g]=Bits(1)<<given[g];array<uint8_t,83>id;for(int x=0;x<N;x++)id[x]=x;for(auto[g,ch]:trie[0].children)initial.ready.push_back(Ready{ch,id});dfs(move(initial));
 cout<<"{\"status\":\""<<(timed?"UNRESOLVED_TIME":overflow?"UNRESOLVED_STORAGE":"COMPLETE")<<"\",\"nodes\":"<<nodes<<",\"action_leaves\":"<<leaves<<",\"position_matchings\":"<<matchings<<",\"prunes\":"<<prunes<<",\"forced_actions\":"<<forced<<",\"max_processed_trie_nodes\":"<<maxdone<<",\"max_singleton_names\":"<<maxsingle<<",\"max_branch_depth\":"<<maxdepth<<",\"trie_nodes\":"<<trie.size()-1<<",\"observed_glyphs\":"<<labels.size()<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"witnesses\":[";for(size_t i=0;i<solutions.size();i++){if(i)cout<<',';cout<<solutions[i];}cout<<"]}\n";
}
