// Independent Cartesian product oracle: physical card positions, no prefix trie.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
struct Op{int x,y,cat;array<int,9> inv;};
int main(int argc,char**argv){
 ifstream in(argv[1]);ofstream out(argv[2]);int n,A=stoi(argv[4]);in>>n;vector<vector<int>>ct(9);int L=0;
 for(auto &b:ct){int l;in>>l;b.resize(l);for(int &x:b)in>>x;L+=l;}
 map<pair<int,string>,unsigned long long>tab;vector<int>R{0};array<int,9>S;vector<vector<int>>banks;
 auto choose=[&](auto&&self,int v)->void{if(R.size()==A){banks.push_back(R);return;}for(int j=v;j<n;j++){R.push_back(j);self(self,j+1);R.pop_back();}};choose(choose,1);
 unsigned long long full=0,blocks=0;auto start=chrono::steady_clock::now();
 for(auto bank:banks){R=bank;bool inside[9]={};for(int v:R)inside[v]=true;bool possible=true;for(auto b:ct)if(!inside[b[0]])possible=false;
 for(int j=0;j<n;j++)S[j]=j;
 do{++blocks;if(!possible)continue;int invS[9];for(int j=0;j<n;j++)invS[S[j]]=j;vector<Op>dom[5];int crossed=0;
 for(int a=0;a<A;a++){
  int pre=invS[R[a]];crossed+=!inside[pre];
  for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
   Op op;op.x=x;op.y=y;int u[9];for(int j=0;j<n;j++)u[j]=S[j];swap(u[x],u[y]);for(int j=0;j<n;j++)op.inv[u[j]]=j;
   if(inside[op.inv[R[a]]])continue;
   bool allowed=true;for(auto b:ct)if(b.size()>1&&b[0]==R[a]&&!inside[op.inv[b[1]]])allowed=false;
   if(!allowed)continue;op.cat=inside[pre]?-1:inside[x]&&inside[y]?0:!inside[x]&&!inside[y]?1:2;dom[a].push_back(op);
  }
 }
 const Op*pick[5]={};
 auto visit=[&](auto&&self,int a)->void{
  if(a<A){for(auto &op:dom[a]){pick[a]=&op;self(self,a+1);}return;}
  ++full;string text;int names[5]={-1,-1,-1,-1,-1},used=0;
  for(auto b:ct){int pos[9];for(int j=0;j<n;j++)pos[j]=j;
   for(int card:b){int letter=-1;for(int q=0;q<A;q++)if(pos[card]==R[q])letter=q;if(letter<0)return;
    if(names[letter]<0)names[letter]=used++;text+=char('0'+names[letter]);for(int j=0;j<n;j++)pos[j]=pick[letter]->inv[pos[j]];
   }
  }
  int nf=0,ng=0;for(int j=0;j<A;j++){nf+=pick[j]->cat==0;ng+=pick[j]->cat==1;}tab[{crossed*100+nf*10+ng,text}]++;
 };visit(visit,0);
 }while(next_permutation(S.begin(),S.begin()+n));}
 for(auto [p,v]:tab)out<<p.first<<'\t'<<p.second<<'\t'<<v<<'\n';
 cerr<<"{\"blocks\":"<<blocks<<",\"full_checks\":"<<full<<",\"coefficient_cells\":"<<tab.size()<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
