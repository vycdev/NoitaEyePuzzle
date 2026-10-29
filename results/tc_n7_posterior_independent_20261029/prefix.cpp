// Independent three-clock TC census; physical gather deck and complete source projections.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 if(argc!=3)return 2;int n=stoi(argv[1]);if(n!=5&&n!=7)return 3;ofstream out(argv[2]);
 set<string> sources;
 for(int b=0;b<3;b++)for(int l=0;l<3;l++)for(int r=0;r<3;r++)if(l!=r)
 for(int x=0;x<3;x++)for(int a=0;a<3;a++)for(int c=0;c<3;c++)for(int d=0;d<3;d++)if(a!=c&&a!=d&&c!=d){
  int z[9][3];for(int i=0;i<9;i++){z[i][0]=b;z[i][1]=i<3?l:r;z[i][2]=i<3?x:(i==3?a:(i==5?d:c));}
  int ren[3]={-1,-1,-1}, next=0;string s;
  for(auto &row:z)for(int u:row){if(ren[u]<0)ren[u]=next++;s.push_back('0'+ren[u]);}sources.insert(s);
 }
 if(sources.size()!=54)return 4;vector<string> texts(sources.begin(),sources.end());
 unordered_map<string,unsigned long long> cells;array<int,7>S; iota(S.begin(),S.begin()+n,0);unsigned long long keys=0;
 do{
  int k=0,mask=0;for(int r=0;r<3;r++)k+=S[r]>=3;vector<array<int,3>> options[3];
  for(int a=0;a<3;a++){
   int q=find(S.begin(),S.begin()+n,a)-S.begin();if(q>=3)mask|=1<<a;
   for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
    array<int,7> T{0,1,2,3,4,5,6};swap(T[x],T[y]);bool valid=true;
    for(int r=0;r<3;r++)if(S[T[r]]==a)valid=false;
    if(valid)options[a].push_back({x,y,(x<3&&y<3)?0:((x>=3&&y>=3)?1:2)});
   }
  }
  for(auto p0:options[0])for(auto p1:options[1])for(auto p2:options[2]){
   keys++;array<array<int,3>,3> pp{p0,p1,p2};array<array<int,7>,3> U;
   for(int a=0;a<3;a++){U[a]=S;swap(U[a][pp[a][0]],U[a][pp[a][1]]);}
   for(int h=0;h<54;h++){
    auto &t=texts[h];string q;int label[7];fill(label,label+7,-1);int nxt=0;
    for(int row=0;row<9;row++){
     array<int,7>D{0,1,2,3,4,5,6};
     for(int j=0;j<3;j++){
      int a=t[3*row+j]-'0',v=D[a];if(label[v]<0)label[v]=nxt++;q.push_back('0'+label[v]);
      auto old=D;for(int i=0;i<n;i++)D[i]=old[U[a][i]];
     }
    }
    q.push_back(char(h+33));q.push_back(char(k+48));q.push_back(char(mask+48));for(auto p:pp)q.push_back(char(p[2]+48));cells[q]++;
   }
  }
 }while(next_permutation(S.begin(),S.begin()+n));
 vector<pair<string,unsigned long long>> sorted(cells.begin(),cells.end());sort(sorted.begin(),sorted.end());
 for(auto &p:sorted){out<<p.first.substr(0,27)<<' '<<int((unsigned char)p.first[27])-33<<' '<<p.first.substr(28)<<' '<<p.second<<'\n';}
 cerr<<"n "<<n<<" keys "<<keys<<" weighted_cases "<<keys*54<<" cells "<<cells.size()<<"\n";
}
