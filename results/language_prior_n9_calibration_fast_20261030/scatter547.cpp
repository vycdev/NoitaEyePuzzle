// Independent card-position scatter oracle. No deck-gather decoding is used.
// Exhausts all reader/shuffle/action triples; necessary first-step constraints
// remove triples that cannot decode the first two observed cards of a reset.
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
struct Move {array<int,9>inverse;int x,y;};
int main(int argc,char**argv){
 ifstream in(argv[1]);ofstream out(argv[2]);int n;in>>n;
 vector<vector<int>>ct(9);for(auto &b:ct){int z;in>>z;b.resize(z);for(int &x:b)in>>x;}
 auto start=chrono::steady_clock::now();map<pair<int,string>,uint64_t>counts;
 uint64_t blocks=0,tuples=0,complete=0;
 for(int r1=1;r1<n;r1++)for(int r2=r1+1;r2<n;r2++){
  int readers[3]={0,r1,r2},name_at[9];fill(name_at,name_at+9,-1);
  for(int a=0;a<3;a++)name_at[readers[a]]=a;
  bool viable=true;for(auto &b:ct)if(name_at[b[0]]<0)viable=false;
  if(!viable)continue;
  array<int,9>s;for(int j=0;j<n;j++)s[j]=j;
  do{
   ++blocks;int k=0;for(int a=0;a<3;a++){
    int pre=find(s.begin(),s.begin()+n,readers[a])-s.begin();k+=name_at[pre]<0;
   }
   vector<Move>dom[3];
   for(int a=0;a<3;a++)for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
    Move m;m.x=x;m.y=y;for(int src=0;src<n;src++){
     int dest=src==x?y:src==y?x:src;m.inverse[s[dest]]=src;
    }
    bool legal=true;for(int r:readers)if(m.inverse[readers[a]]==r)legal=false;
    if(!legal)continue;
    bool first=true;for(auto &b:ct)if(b.size()>1&&b[0]==readers[a]&&name_at[m.inverse[b[1]]]<0)first=false;
    if(first)dom[a].push_back(m);
   }
   for(auto &a:dom[0])for(auto &b:dom[1])for(auto &c:dom[2]){
    ++tuples;const Move*moves[3]={&a,&b,&c};bool ok=true;string text;
    for(auto &body:ct){array<int,9>pos;for(int j=0;j<n;j++)pos[j]=j;
     for(int card:body){int letter=name_at[pos[card]];if(letter<0){ok=false;break;}
      text.push_back(char('0'+letter));array<int,9>next;
      for(int j=0;j<n;j++)next[j]=moves[letter]->inverse[pos[j]];pos=next;
     }
     if(!ok)break;
    }
    if(!ok)continue;++complete;
    int ren[3]={-1,-1,-1},used=0;for(char &ch:text){int v=ch-'0';if(ren[v]<0)ren[v]=used++;ch=char('0'+ren[v]);}
    int nf=0,ng=0;for(int j=0;j<3;j++){
     int pre=find(s.begin(),s.begin()+n,readers[j])-s.begin();if(name_at[pre]>=0)continue;
     bool x=name_at[moves[j]->x]>=0,y=name_at[moves[j]->y]>=0;nf+=x&&y;ng+=!x&&!y;
    }
    ++counts[{100*k+10*nf+ng,text}];
   }
  }while(next_permutation(s.begin(),s.begin()+n));
 }
 for(auto &[v,count]:counts)out<<v.first<<'\t'<<v.second<<'\t'<<count<<'\n';
 cerr<<"{\"blocks\":"<<blocks<<",\"filtered_tuples\":"<<tuples<<",\"complete_keys\":"<<complete<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
