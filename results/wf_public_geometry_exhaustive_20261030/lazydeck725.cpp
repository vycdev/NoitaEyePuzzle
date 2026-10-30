// Report-only arbitrary initial deck. Chronological physical constraints, no LM.
#include <array>
#include <vector>
#include <string>
#include <fstream>
#include <chrono>
#include <algorithm>
using namespace std;using P=array<int,83>;
struct Node{int parent,face,depth;vector<pair<int,int>> children;};
array<array<P,2>,41> U;
vector<Node> trie;vector<int> order,text;vector<vector<int>> paths;vector<P> perm,back;
array<int,83> face_site,site_face;array<int,41> choice;
int Amax,assigned=0,used_selectors=0,maxassigned=0,maxselectors=0,maxprogress=0,maxdepth=0;
unsigned long long nodes=0,reader_options=0,selector_options=0,reader_variables=0,selector_variables=0;
bool stopped=false,found=false;double cap;chrono::steady_clock::time_point start;
ofstream out,progress;double next_report=10;
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
void preorder(int n){for(auto x:trie[n].children){order.push_back(x.second);preorder(x.second);}}
void emit(int maximum){
 found=true;P deck;vector<int> freefaces;
 for(int c=0;c<83;c++)if(face_site[c]<0)freefaces.push_back(c);int j=0;
 for(int x=0;x<83;x++)deck[x]=site_face[x]<0?freefaces[j++]:site_face[x];
 out<<"{\"A\":"<<maximum+1<<",\"deck\":[";for(int x=0;x<83;x++){if(x)out<<",";out<<deck[x];}
 out<<"],\"choices\":[";for(int a=0;a<=maximum;a++){if(a)out<<",";out<<choice[a];}out<<"],\"pt\":[";
 for(size_t b=0;b<paths.size();b++){if(b)out<<",";out<<"[";for(size_t t=0;t<paths[b].size();t++){if(t)out<<",";out<<text[paths[b][t]];}out<<"]";}out<<"]}";
}
void dfs(int k,int maximum);
void use(int k,int a,int maximum){
 int n=order[k],p=trie[n].parent;text[n]=a;maximum=max(maximum,a);
 auto next=[&](int bit){for(int x=0;x<83;x++){perm[n][x]=perm[p][U[a][bit][x]];back[n][perm[n][x]]=x;}dfs(k+1,maximum);};
 if(choice[a]>=0)next(choice[a]);
 else {selector_variables++;used_selectors++;maxselectors=max(maxselectors,used_selectors);
   for(int b=0;b<2&&!stopped&&!found;b++){selector_options++;choice[a]=b;next(b);}choice[a]=-1;used_selectors--;}
}
void dfs(int k,int maximum){
 if(stopped||found)return;
 maxprogress=max(maxprogress,k);maxassigned=max(maxassigned,assigned);
 if(k>0)maxdepth=max(maxdepth,trie[order[k-1]].depth);
 if(k==(int)order.size()){emit(maximum);return;}
 if((++nodes&16383)==0){double now=elapsed();
   if(now>=next_report){progress<<"{\"seconds\":"<<now<<",\"nodes\":"<<nodes<<",\"maximum_consistent_trie_edges\":"<<maxprogress<<",\"reader_options\":"<<reader_options<<",\"selector_options\":"<<selector_options<<",\"maximum_assigned_cards\":"<<maxassigned<<"}\n";progress.flush();next_report=now+10;}
   if(now>=cap){stopped=true;return;}
 }
 int n=order[k],p=trie[n].parent,c=trie[n].face;
 if(face_site[c]>=0){int site=back[p][face_site[c]];if(site%2||site/2>=Amax)return;use(k,site/2,maximum);}
 else {reader_variables++;
   for(int a=0;a<Amax&&!stopped&&!found;a++){
     int initialsite=perm[p][2*a];if(site_face[initialsite]>=0)continue;
     reader_options++;face_site[c]=initialsite;site_face[initialsite]=c;assigned++;
     use(k,a,maximum);
     assigned--;face_site[c]=-1;site_face[initialsite]=-1;
   }
 }
}
int main(int argc,char **argv){
 if(argc!=6)return 2;
 ifstream g(argv[1]);int ng;g>>ng;bool got=false;
 for(int j=0;j<ng;j++){string id;g>>id;for(int a=0;a<41;a++)for(int b=0;b<2;b++)for(int x=0,v;x<83;x++){g>>v;if(id=="WF11")U[a][b][x]=v;}if(id=="WF11")got=true;}if(!got)return 3;
 ifstream in(argv[2]);int nb;in>>Amax>>nb;trie.push_back({-1,-1,0,{}});
 for(int b=0;b<nb;b++){int L,p=0;in>>L;vector<int> path;
   for(int t=0;t<L;t++){int c,next=-1;in>>c;for(auto z:trie[p].children)if(z.first==c)next=z.second;
     if(next<0){next=trie.size();trie.push_back({p,c,t+1,{}});trie[p].children.push_back({c,next});}p=next;path.push_back(p);
   }paths.push_back(path);
 }
 preorder(0);perm.resize(trie.size());back.resize(trie.size());text.resize(trie.size());
 for(int x=0;x<83;x++)perm[0][x]=back[0][x]=x;
 face_site.fill(-1);site_face.fill(-1);choice.fill(-1);for(int a=0;a<3;a++)choice[a]=0;
 if(string(argv[5])!="-"){
   ifstream known(argv[5]);for(int x=0,c;x<83;x++){known>>c;site_face[x]=c;face_site[c]=x;}assigned=83;
   for(int a=0;a<41;a++)known>>choice[a];if(!known)return 4;
 }
 cap=stod(argv[4]);start=chrono::steady_clock::now();out.open(argv[3]);progress.open(string(argv[3])+".progress.jsonl");out<<"{\"key\":";
 dfs(0,-1);if(!found)out<<"null";
 out<<",\"found\":"<<(found?"true":"false")<<",\"exhausted\":"<<(!stopped&&!found?"true":"false")<<",\"capped\":"<<(stopped?"true":"false")<<",\"seconds\":"<<elapsed()<<",\"nodes\":"<<nodes<<",\"reader_variables\":"<<reader_variables<<",\"reader_options\":"<<reader_options<<",\"selector_variables\":"<<selector_variables<<",\"selector_options\":"<<selector_options<<",\"maximum_consistent_trie_edges\":"<<maxprogress<<",\"total_trie_edges\":"<<order.size()<<",\"maximum_body_depth\":"<<maxdepth<<",\"maximum_assigned_cards\":"<<maxassigned<<",\"maximum_assigned_selectors\":"<<maxselectors<<"}\n";
}
