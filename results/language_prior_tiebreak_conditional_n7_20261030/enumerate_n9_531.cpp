// Step518 complete legal-key enumeration, N5/N7/N9,m1,A3,F=readers.
// Fixed named canonical ciphertext; every accepted key has D0=identity.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <tuple>
#include <vector>
using namespace std;
struct Action {array<int,9>u;int cat,x,y;};
struct Value {uint64_t count=0;string witness;};
string join(const int*p,int n){string out;for(int i=0;i<n;i++){if(i)out+=',';out+=to_string(p[i]);}return out;}
int main(int argc,char**argv){
 ifstream in(argv[1]);ofstream out(argv[2]);int n;in>>n;if(n!=5&&n!=7&&n!=9)return 2;
 int lens[9],L=0;vector<vector<int>>ct(9);
 for(int i=0;i<9;i++){in>>lens[i];L+=lens[i];ct[i].resize(lens[i]);for(int &x:ct[i])in>>x;}
 if(ct[0][0]!=0)return 3;
 auto start=chrono::steady_clock::now();map<pair<int,string>,Value>table;
 uint64_t all_combinations=0,after_prefix=0,complete=0,blocks=0; bool capped=false; double cap=argc>3?stod(argv[3]):1e100;
 // A reader set omitting initial output0 cannot decode even the first symbol.
 for(int r1=1;r1<n;r1++)for(int r2=r1+1;r2<n;r2++){
  int reads[3]={0,r1,r2};bool inside[9]={};for(int x:reads)inside[x]=true;
  array<int,9>s;for(int i=0;i<n;i++)s[i]=i;
  do{
   if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){capped=true;goto emit;}
   ++blocks;
   array<int,9>inv;for(int i=0;i<n;i++)inv[s[i]]=i;int k=0;
   for(int a=0;a<3;a++)k+=!inside[inv[reads[a]]];
   vector<Action>dom[3];
   for(int a=0;a<3;a++)for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
    Action z;z.u=s;swap(z.u[x],z.u[y]);bool ok=true;
    for(int b=0;b<3;b++)if(z.u[reads[b]]==reads[a])ok=false;
    if(!ok)continue;
    z.cat=inside[inv[reads[a]]]?-1:(inside[x]&&inside[y]?0:(!inside[x]&&!inside[y]?1:2));
    z.x=x;z.y=y;dom[a].push_back(z);
   }
   all_combinations+=uint64_t(dom[0].size())*dom[1].size()*dom[2].size();
   // Necessary one-step tests use each body's actual initial reader. This
   // works for arbitrary nulls too; no planted opening/tree is assumed.
   bool first_ok=true;
   for(int b=0;b<9;b++)if(find(reads,reads+3,ct[b][0])==reads+3)first_ok=false;
   if(!first_ok)continue;
   vector<Action>filtered[3];
   for(int j=0;j<3;j++)for(const auto &u:dom[j]){
    bool ok=true;
    for(int b=0;b<9;b++)if(lens[b]>1 && ct[b][0]==reads[j]){
     bool found=false;for(int a=0;a<3;a++)if(u.u[reads[a]]==ct[b][1])found=true;
     if(!found)ok=false;
    }
    if(ok)filtered[j].push_back(u);
   }
   for(const auto &u0:filtered[0]){
    for(const auto &u1:filtered[1])for(const auto &u2:filtered[2]){
     ++after_prefix;const Action*us[3]={&u0,&u1,&u2};string pt;pt.reserve(L);bool ok=true;
     for(int body=0;body<9&&ok;body++){
      array<int,9>deck,next;for(int i=0;i<n;i++)deck[i]=i;
      for(int c:ct[body]){
       int a=0;while(a<3&&deck[reads[a]]!=c)a++;
       if(a==3){ok=false;break;}pt.push_back(char('0'+a));
       for(int i=0;i<n;i++)next[i]=deck[us[a]->u[i]];deck=next;
      }
     }
     if(!ok)continue;++complete;
     int names[3]={-1,-1,-1},used=0;for(char&c:pt){int a=c-'0';if(names[a]<0)names[a]=used++;c=char('0'+names[a]);}
     int nf=0,ng=0;for(int a=0;a<3;a++){nf+=us[a]->cat==0;ng+=us[a]->cat==1;}
     auto &value=table[{k*100+nf*10+ng,pt}];
     if(value.count++==0){
      int pairs[6]={u0.x,u0.y,u1.x,u1.y,u2.x,u2.y};
      // Save the letter rename to reconstruct legal witness readers/actions.
      int renamed_reads[3];int renamed_pairs[6];
      for(int a=0;a<3;a++)if(names[a]<0)names[a]=used++;
      for(int a=0;a<3;a++){
       renamed_reads[names[a]]=reads[a];renamed_pairs[2*names[a]]=pairs[2*a];renamed_pairs[2*names[a]+1]=pairs[2*a+1];
      }
      value.witness=join(s.data(),n)+"\t"+join(renamed_reads,3)+"\t"+join(renamed_pairs,6);
     }
    }
   }
  }while(next_permutation(s.begin(),s.begin()+n));
 }
 emit:
 for(auto &[key,value]:table)out<<key.first<<'\t'<<key.second<<'\t'<<value.count<<'\t'<<value.witness<<'\n';
 cerr<<"{\"N\":"<<n<<",\"key_combinations_containing_first_label\":"<<all_combinations
 <<",\"blocks\":"<<blocks<<",\"capped\":"<<(capped?"true":"false")<<",\"after_opening_filter\":"<<after_prefix<<",\"complete_keys\":"<<complete
 <<",\"coefficient_cells\":"<<table.size()<<",\"seconds\":"
 <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
