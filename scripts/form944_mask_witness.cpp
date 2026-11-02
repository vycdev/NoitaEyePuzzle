// Known-random-key witnesses for the complete36 same-clock equality masks.
// No actual Eye faces, scorer, corpus, fitted key, or unknown-key solver input.
#include "form944_engine.cpp"
#include <fstream>
#include <iostream>
#include <random>
#include <string>
using Matrix=array<array<int,64>,9>;
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream input(argv[1]);int cls[64][9],kind[9][9][64]={};for(auto&line:cls)for(int&x:line)input>>x;for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int t=0;t<64;t++)input>>kind[i][j][t];if(!input)return 3;
 const char*names[6]={"T1","H2","H3","B3","L1","B2"};mt19937_64 rng(944130000);
 for(int rule=0;rule<6;rule++)for(int A:{27,30}){
  init923(A,rule);int seen[9][9][64]={};int needed=0;for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int t=0;t<64;t++)needed+=kind[i][j][t]==0;
  string path=string(argv[2])+"/witness_"+names[rule]+"_"+to_string(A)+".jsonl";ofstream packets(path);int completed=0,attempts=0,saved=0,remaining=needed;auto start=chrono::steady_clock::now();
  while((remaining||completed<20)&&attempts<4096&&chrono::duration<double>(chrono::steady_clock::now()-start).count()<90){
   attempts++;int w[6];for(int&x:w)x=rng()%A;int mul=1+rng()%82,off=rng()%83,initial[83],actions[30*83];expand923(w,mul,off,initial,actions);int deck[9][83];for(auto&d:deck)copy(initial,initial+83,d);Matrix pt{},cipher{};bool ok=true;
   for(int t=0;t<64&&ok;t++){
    int idx[9][83],shift[9]={};for(int b=0;b<9;b++){fill(idx[b],idx[b]+83,-1);for(int a=0;a<A;a++)idx[b][deck[b][reads[a]]]=a;for(int s=max(0,t-3);s<t;s++)shift[b]+=pt[b][s]+1;}
    vector<vector<int>> members;for(int c=0;c<9;c++){vector<int>m;for(int b=0;b<9;b++)if(cls[t][b]==c)m.push_back(b);if(!m.empty())members.push_back(m);}
    vector<vector<int>> choices;for(auto&m:members){vector<int>v;for(int face=0;face<83;face++){bool all=true;for(int b:m)all&=idx[b][face]>=0;if(all)v.push_back(face);}choices.push_back(v);if(v.empty())ok=false;}if(!ok)break;
    vector<int> order(members.size());iota(order.begin(),order.end(),0);stable_sort(order.begin(),order.end(),[&](int x,int y){return choices[x].size()<choices[y].size();});bool usedface[83]={};int facebody[9];fill(facebody,facebody+9,-1);
    auto letter=[&](int b,int face){return ((idx[b][face]-shift[b])%A+A)%A;};
    function<bool(int)> assign=[&](int d){if(d==(int)order.size())return true;int g=order[d];auto v=choices[g];shuffle(v.begin(),v.end(),rng);
     auto score=[&](int face){int s=0;for(int x:members[g])for(int y=0;y<9;y++)if(x!=y&&(facebody[y]>=0||find(members[g].begin(),members[g].end(),y)!=members[g].end())){int i=min(x,y),j=max(x,y);if(kind[i][j][t]!=0)continue;bool eq=letter(x,face)==letter(y,facebody[y]>=0?facebody[y]:face);int bit=eq?1:2;if(!(seen[i][j][t]&bit))s+=eq?100:1;}return s;};
     stable_sort(v.begin(),v.end(),[&](int x,int y){return score(x)>score(y);});
     for(int face:v)if(!usedface[face]){usedface[face]=true;for(int b:members[g])facebody[b]=face;if(assign(d+1))return true;for(int b:members[g])facebody[b]=-1;usedface[face]=false;}return false;
    };
    if(!assign(0)){ok=false;break;}
    for(int b=0;b<9;b++){cipher[b][t]=facebody[b];pt[b][t]=letter(b,facebody[b]);int next[83];for(int p=0;p<83;p++)next[p]=deck[b][t<3?(p+1)%83:actions[pt[b][t-3]*83+p]];copy(next,next+83,deck[b]);}
   }
   if(!ok)continue;completed++;bool fresh=false;
   for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int t=0;t<64;t++){
    if((cipher[i][t]==cipher[j][t])!=(cls[t][i]==cls[t][j]))abort();bool eq=pt[i][t]==pt[j][t];if(kind[i][j][t]==1&&!eq)abort();if(kind[i][j][t]==2&&eq)abort();int bit=eq?1:2;if(!(seen[i][j][t]&bit)){fresh|=kind[i][j][t]==0;int old=seen[i][j][t];seen[i][j][t]|=bit;if(kind[i][j][t]==0&&old!=3&&seen[i][j][t]==3)remaining--;}
   }
   if(fresh||completed<=2){saved++;packets<<"{\"A\":"<<A<<",\"rule\":\""<<names[rule]<<"\",\"key\":{\"A\":"<<A<<",\"w\":[";for(int j=0;j<6;j++)packets<<(j?",":"")<<w[j];packets<<"],\"mul\":"<<mul<<",\"off\":"<<off<<"},\"plaintext\":[";for(int b=0;b<9;b++){packets<<(b?",[":"[");for(int t=0;t<64;t++)packets<<(t?",":"")<<pt[b][t];packets<<"]";}packets<<"],\"ciphertext\":[";for(int b=0;b<9;b++){packets<<(b?",[":"[");for(int t=0;t<64;t++)packets<<(t?",":"")<<cipher[b][t];packets<<"]";}packets<<"]}"<<endl;}
  }
  cout<<"{\"rule\":\""<<names[rule]<<"\",\"A\":"<<A<<",\"successful_known_keys\":"<<completed<<",\"attempts\":"<<attempts<<",\"saved_witnesses\":"<<saved<<",\"free_cells\":"<<needed<<",\"unresolved_free_cells\":"<<remaining<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}"<<endl;
 }
}
