// Independent fixed-bank TC decoder. Input is canonical named ciphertext, nine bodies.
// Output one line per retained physical key: type, full canonical plaintext, full witness.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 if(argc!=3) return 2; ifstream in(argv[1]); ofstream out(argv[2]); int n; in>>n; if(n!=7) return 3;
 array<vector<int>,9> ct; for(auto &r:ct){int l;in>>l; for(int j=0,x;j<l;j++){in>>x;r.push_back(x);}}
 array<int,7>s; iota(s.begin(),s.end(),0); unsigned long long tested=0, retained=0;
 for(int b=1;b<7;b++)for(int c=b+1;c<7;c++){
  array<int,3> R{0,b,c}; array<bool,7> F{};for(auto x:R)F[x]=true;
  iota(s.begin(),s.end(),0);
  do {
   int k=0, mask=0;for(int x:R) k+=!F[s[x]];
   vector<array<int,3>> opts[3];
   for(int a=0;a<3;a++){
    int q=find(s.begin(),s.end(),R[a])-s.begin(); if(!F[q]) mask|=1<<a;
    for(int x=0;x<7;x++)for(int y=x+1;y<7;y++){
     auto t=array<int,7>{0,1,2,3,4,5,6}; swap(t[x],t[y]);bool legal=true;
     for(int r:R) if(s[t[r]]==R[a])legal=false;
     if(legal)opts[a].push_back({x,y,F[x]&&F[y]?0:(!F[x]&&!F[y]?1:2)});
    }
   }
   for(auto p0:opts[0])for(auto p1:opts[1])for(auto p2:opts[2]){
    tested++; array<array<int,3>,3> pp{p0,p1,p2}; array<array<int,7>,3> U;
    for(int a=0;a<3;a++){U[a]=s;swap(U[a][pp[a][0]],U[a][pp[a][1]]);}
    array<vector<int>,9> pt; bool ok=true; int rename[3]={-1,-1,-1}, next=0;
    for(int row=0;row<9 && ok;row++){
     array<int,7>d{0,1,2,3,4,5,6};
     for(int value:ct[row]){
      int a=0;while(a<3 && d[R[a]]!=value)a++;if(a==3){ok=false;break;}
      if(rename[a]<0)rename[a]=next++;
      pt[row].push_back(rename[a]);auto old=d;for(int j=0;j<7;j++)d[j]=old[U[a][j]];
     }
    }
    if(!ok)continue; retained++;
    out<<k<<' '<<mask;for(auto p:pp)out<<' '<<p[2];out<<' ';
    for(auto &row:pt)for(auto x:row)out<<char('0'+x);out<<' ';
    for(auto x:R)out<<x;out<<' ';for(auto x:s)out<<x;out<<' ';
    for(auto p:pp)out<<p[0]<<p[1];out<<'\n';
   }
  }while(next_permutation(s.begin(),s.end()));
 }
 cerr<<"tested "<<tested<<" retained "<<retained<<"\n";
}
