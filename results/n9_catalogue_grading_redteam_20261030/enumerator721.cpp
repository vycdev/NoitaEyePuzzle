// Independent exhaustive fixed-(reader, shuffle) census; positions of cards,
// rather than a prefix trie or the original enumerator's deck decoder.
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
struct Choice { array<int,9> inv; int x,y,kind; };
struct Entry { uint64_t count=0; string witness; };
static string vec(const int *v,int n) {string s;for(int i=0;i<n;i++){if(i)s+=',';s+=to_string(v[i]);}return s;}
int main(int argc,char **argv){
 if(argc!=3)return 2;ifstream in(argv[1]);ofstream out(argv[2]);int n;if(!(in>>n)||n<4||n>9)return 3;
 vector<vector<int>> bodies(9);for(auto &b:bodies){int len;in>>len;for(int i=0,c;i<len;i++){in>>c;b.push_back(c);}}
 if(bodies[0].empty()||bodies[0][0]!=0)return 4;
 auto start=chrono::steady_clock::now();map<pair<string,int>,Entry> census;uint64_t blocks=0,legal=0,filtered=0,found=0;
 for(int j=1;j<n;j++)for(int k=j+1;k<n;k++){
  int readers[3]={0,j,k}; bool isreader[9]={};for(int r:readers)isreader[r]=true;
  array<int,9> sh{};for(int i=0;i<n;i++)sh[i]=i;
  do {
   ++blocks;array<int,9> inverse{};for(int p=0;p<n;p++)inverse[sh[p]]=p;
   int outside=0;for(int r:readers)outside+=!isreader[inverse[r]];
   vector<Choice> all[3],good[3];
   for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
    auto action=sh;swap(action[x],action[y]);array<int,9> inv{};for(int i=0;i<n;i++)inv[action[i]]=i;
    for(int a=0;a<3;a++){
     bool ok=true;for(int r:readers)if(action[r]==readers[a])ok=false;if(!ok)continue;
     int kind=isreader[inverse[readers[a]]]?-1:(isreader[x]&&isreader[y]?0:(!isreader[x]&&!isreader[y]?1:2));
     Choice c{inv,x,y,kind};all[a].push_back(c);
     // Exact first-step necessity only; all later decoding is physical.
     for(auto &b:bodies){if(b.empty()||b[0]!=readers[a]||b.size()<2)continue;bool possible=false;for(int r:readers)if(action[r]==b[1])possible=true;if(!possible)ok=false;}
     if(ok)good[a].push_back(c);
    }
   }
   legal+=(uint64_t)all[0].size()*all[1].size()*all[2].size();
   bool first=true;for(auto &b:bodies)if(!b.empty()&&!isreader[b[0]])first=false;if(!first)continue;
   for(const auto &a:good[0])for(const auto &b:good[1])for(const auto &c:good[2]){
    ++filtered;const Choice *actions[]={&a,&b,&c};string text;bool valid=true;
    for(auto &body:bodies){array<int,9> pos{};for(int i=0;i<n;i++)pos[i]=i;
     for(int card:body){int letter=0;while(letter<3&&readers[letter]!=pos[card])letter++;if(letter==3){valid=false;break;}text.push_back('0'+letter);for(int cardnum=0;cardnum<n;cardnum++)pos[cardnum]=actions[letter]->inv[pos[cardnum]];}
     if(!valid)break;
    }
    if(!valid)continue;++found;int ren[3]={-1,-1,-1},next=0;for(char &ch:text){int t=ch-'0';if(ren[t]<0)ren[t]=next++;ch='0'+ren[t];}
    int nf=0,ng=0;for(auto action:actions){nf+=action->kind==0;ng+=action->kind==1;}int state=100*outside+10*nf+ng;
    auto &entry=census[{text,state}];if(!entry.count){for(int i=0;i<3;i++)if(ren[i]<0)ren[i]=next++;int rr[3],pp[6];for(int i=0;i<3;i++){rr[ren[i]]=readers[i];pp[2*ren[i]]=actions[i]->x;pp[2*ren[i]+1]=actions[i]->y;}entry.witness=vec(sh.data(),n)+'\t'+vec(rr,3)+'\t'+vec(pp,6);}entry.count++;
   }
  }while(next_permutation(sh.begin(),sh.begin()+n));
 }
 for(auto &e:census)out<<e.first.second<<'\t'<<e.first.first<<'\t'<<e.second.count<<'\t'<<e.second.witness<<'\n';
 cerr<<"{\"blocks\":"<<blocks<<",\"legal\":"<<legal<<",\"filtered\":"<<filtered<<",\"complete_keys\":"<<found<<",\"cells\":"<<census.size()<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
