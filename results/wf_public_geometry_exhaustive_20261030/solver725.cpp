// Exhaustive affine deck / lazy shared selector DFS. One thread, C++17.
#include <array>
#include <vector>
#include <string>
#include <fstream>
#include <chrono>
#include <algorithm>
#include <stdexcept>
using namespace std;
using P=array<unsigned char,83>;
struct Geometry {string id; array<array<P,2>,41> u,back;};
struct Node {int parent,face;vector<pair<int,int>> children;};
vector<Geometry> menu;
vector<Node> trie;
vector<vector<int>> paths;
vector<int> order,ranknode;
vector<P> state;
vector<int> text;
array<int,41> choices;
int amin,amax,alpha,beta;string fault;
unsigned long long nodes=0,branches=0,keys=0;
bool timedout=false,comma=false;
chrono::steady_clock::time_point began;
double cap;
ofstream out;
Geometry *geom;
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-began).count();}
void emit(int maximum){
 int A=maximum+1;if(A<amin)return;
 if(comma)out<<",";comma=true;keys++;
 out<<"{\"geometry\":\""<<geom->id<<"\",\"alpha\":"<<alpha<<",\"beta\":"<<beta<<",\"A\":"<<A<<",\"choices\":[";
 for(int a=0;a<A;a++){if(a)out<<",";out<<choices[a];}out<<"],\"pt\":[";
 for(size_t b=0;b<paths.size();b++){if(b)out<<",";out<<"[";for(size_t t=0;t<paths[b].size();t++){if(t)out<<",";out<<text[paths[b][t]];}out<<"]";}out<<"]}";
}
void dfs(int k,int maximum){
 if(timedout)return;
 if(k==(int)order.size()){emit(maximum);return;}
 if((++nodes&16383)==0 && elapsed()>cap){timedout=true;return;}
 int n=order[k],parent=trie[n].parent,site=state[parent][trie[n].face];
 int readsite=site-(fault=="reader_off_one"?1:0);
 if(readsite<0 || readsite%2 || readsite/2>=amax)return;
 int a=readsite/2;text[n]=a;maximum=max(maximum,a);
 auto descend=[&](int bit){
   const P& u=geom->back[a][bit];
   for(int c=0;c<83;c++)state[n][c]=u[state[parent][c]];
   dfs(k+1,maximum);
 };
 if(choices[a]>=0)descend(choices[a]);
 else {branches++;for(int bit=0;bit<2 && !timedout;bit++){choices[a]=bit;descend(bit);}choices[a]=-1;}
}
struct Front {int node,a;};
// Propagate all currently fixed selectors before making another first-use choice.
// Every frontier is checked immediately; tie-breaking retains fixed body DFS order.
bool append_front(vector<Front>&front,int n,int &maximum){
 if((++nodes&16383)==0 && elapsed()>cap){timedout=true;return false;}
 int site=state[trie[n].parent][trie[n].face];
 int readsite=site-(fault=="reader_off_one"?1:0);
 if(readsite<0 || readsite%2 || readsite/2>=amax)return false;
 int a=readsite/2;text[n]=a;maximum=max(maximum,a);front.push_back({n,a});return true;
}
void search(vector<Front> front,int maximum){
 if(timedout)return;
 while(!front.empty()){
   int known=-1,unknown=-1;
   for(int i=0;i<(int)front.size();i++){
     int &best=choices[front[i].a]>=0?known:unknown;
     if(best<0 || ranknode[front[i].node]<ranknode[front[best].node])best=i;
   }
   if(known<0){
     int a=front[unknown].a;branches++;
     for(int bit=0;bit<2 && !timedout;bit++){choices[a]=bit;search(front,maximum);}
     choices[a]=-1;return;
   }
   auto edge=front[known];front.erase(front.begin()+known);
   int n=edge.node,parent=trie[n].parent;
   const P&u=geom->back[edge.a][choices[edge.a]];
   for(int c=0;c<83;c++)state[n][c]=u[state[parent][c]];
   for(auto child:trie[n].children)if(!append_front(front,child.second,maximum))return;
 }
 emit(maximum);
}
void preorder(int n){for(auto cf:trie[n].children){order.push_back(cf.second);preorder(cf.second);}}
int main(int argc,char **argv){
 if(argc!=6)return 2;
 ifstream g(argv[1]);int ng;g>>ng;menu.resize(ng);
 for(auto &q:menu){g>>q.id;for(int a=0;a<41;a++)for(int b=0;b<2;b++)for(int x=0,v;x<83;x++){g>>v;q.u[a][b][x]=v;}}
 if(!g)throw runtime_error("geometry serialization");
 fault=argv[5];
 for(auto &q:menu)for(int a=0;a<41;a++)for(int b=0;b<2;b++){
   P u=q.u[a][b];
   if(fault=="wrong_composition")for(int x=0;x<83;x++)u[x]=(q.u[a][b][(x+1)%83]+82)%83;
   for(int x=0;x<83;x++)q.back[a][b][u[x]]=x;
 }
 ifstream in(argv[2]);int nc;in>>nc;vector<int> cells(nc);for(int &x:cells)in>>x;int bodies;in>>amin>>amax>>bodies;
 vector<vector<int>> streams(bodies);for(auto &s:streams){int len;in>>len;s.resize(len);for(int &c:s){in>>c;if(c<0||c>=83)throw runtime_error("face range");}}
 if(!in || amax>41 || amin<1)throw runtime_error("input serialization");
 if(fault=="dropped_body")streams.pop_back();
 trie.push_back({-1,-1,{}});int last=0;
 for(auto &s:streams){int p=fault=="no_reset"?last:0;vector<int> path;
   for(int c:s){int next=-1;for(auto z:trie[p].children)if(z.first==c)next=z.second;
     if(next<0){next=trie.size();trie.push_back({p,c,{}});trie[p].children.emplace_back(c,next);}
     p=next;path.push_back(p);
   }paths.push_back(path);last=p;
 }
 preorder(0);ranknode.resize(trie.size());for(int i=0;i<(int)order.size();i++)ranknode[order[i]]=i;
 // Fixed round-robin body order at each depth exposes all reset branches early.
 // The selector search remains DFS. Only the parent-before-child tick order changes.
 if(fault!="body_first"){
   vector<int> depth(trie.size());for(size_t i=1;i<trie.size();i++)depth[i]=depth[trie[i].parent]+1;
   stable_sort(order.begin(),order.end(),[&](int a,int b){return depth[a]!=depth[b]?depth[a]<depth[b]:a<b;});
 }
 state.resize(trie.size());text.resize(trie.size());
 cap=stod(argv[4]);began=chrono::steady_clock::now();out.open(argv[3]);out<<"{\"keys\":[";
 vector<unsigned long long> cellnodes;vector<double> celltimes;vector<int> completed;
 ofstream progress(string(argv[3])+".progress.jsonl");
 for(int cell:cells){geom=&menu.at(cell);auto before=nodes;double t=elapsed();
   for(alpha=1;alpha<83 && !timedout;alpha++)for(beta=0;beta<83 && !timedout;beta++){
     for(int x=0;x<83;x++)state[0][(alpha*x+beta)%83]=x;
     choices.fill(-1);for(int a=0;a<3;a++)choices[a]=0;
     if(fault=="selector_fixed_early")choices.fill(0);
     if(fault=="body_first" || fault=="level_first")dfs(0,-1);
     else {
       vector<Front> front;int maximum=-1;bool good=true;
       for(auto child:trie[0].children)if(!append_front(front,child.second,maximum)){good=false;break;}
       if(good)search(front,maximum);
     }
   }
   cellnodes.push_back(nodes-before);celltimes.push_back(elapsed()-t);completed.push_back(!timedout);
   progress<<"{\"geometry\":\""<<geom->id<<"\",\"nodes\":"<<nodes-before<<",\"seconds\":"<<elapsed()-t<<",\"complete\":"<<(timedout?"false":"true")<<"}\n";progress.flush();
   if(timedout)break;
 }
 out<<"],\"nodes\":"<<nodes<<",\"selector_branches\":"<<branches<<",\"key_cubes\":"<<keys<<",\"seconds\":"<<elapsed()<<",\"complete\":"<<(timedout?"false":"true")<<",\"trie_edges\":"<<order.size()<<",\"cells\":[";
 for(size_t i=0;i<cellnodes.size();i++){if(i)out<<",";out<<"{\"geometry\":\""<<menu[cells[i]].id<<"\",\"nodes\":"<<cellnodes[i]<<",\"seconds\":"<<celltimes[i]<<",\"complete\":"<<(completed[i]?"true":"false")<<"}";}out<<"]}\n";
}
