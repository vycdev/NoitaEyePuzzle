// Exact integer coefficient census for the actual TC N7 prefix (and N5 extension).
// One process/thread. Aggregate by rational-weight type; no floating arithmetic.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <tuple>
#include <vector>
using namespace std;
struct Action {array<int,7> u;int cat;};
using Word=array<int,7>; // t0,t1left,t1right,t2left,t2r1,t2r2,t2r3
Word canonical(Word w) {int names[7];fill(names,names+7,-1);int next=0;
 for(int &x:w){if(names[x]<0)names[x]=next++;x=names[x];}return w;}
uint32_t packed(Word w){uint32_t z=0;for(int i=0;i<7;i++)z|=uint32_t(w[i])<<(3*i);return z;}
int main(int argc,char**argv){
 int n=atoi(argv[1]),mode=atoi(argv[2]);if(n!=5&&n!=7)return 2;
 ofstream out(argv[3]);auto start=chrono::steady_clock::now();
 set<Word> words;
 // Actual source through clock2 after tree rejection: t0 uniform; fork1 two
 // distinct symbols; left BE token uniform; right fork2 three distinct symbols.
 for(int a=0;a<3;a++)for(int b=0;b<3;b++)for(int c=0;c<3;c++)if(b!=c)
 for(int d=0;d<3;d++)for(int e=0;e<3;e++)for(int f=0;f<3;f++)for(int g=0;g<3;g++)
 if(e!=f&&e!=g&&f!=g)words.insert(canonical({a,b,c,d,e,f,g}));
 if(words.size()!=54)return 3;vector<Word> src(words.begin(),words.end());
 // key=(rational weight type, plaintext class, Q). Mode1 computes explicit decks.
 map<tuple<int,int,uint32_t>,uint64_t> joint;
 array<int,7>s;for(int i=0;i<n;i++)s[i]=i;
 uint64_t keys=0,cases=0;int perm=0;
 do{
  ++perm;int k=0;array<int,7>inv;for(int i=0;i<n;i++)inv[s[i]]=i;
  for(int a=0;a<3;a++)k+=(inv[a]>=3);
  vector<Action> dom[3];
  for(int a=0;a<3;a++)for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
   Action z;z.u=s;swap(z.u[x],z.u[y]);bool ok=true;
   for(int b=0;b<3;b++)if(z.u[b]==a)ok=false;
   if(!ok)continue;
   z.cat=inv[a]<3?-1:(y<3?0:(x>=3?1:2));dom[a].push_back(z);
  }
  for(const auto &u0:dom[0])for(const auto &u1:dom[1])for(const auto &u2:dom[2]){
   ++keys;const Action* us[3]={&u0,&u1,&u2};int nf=0,ng=0;
   for(int a=0;a<3;a++){nf+=us[a]->cat==0;ng+=us[a]->cat==1;}
   int state=k*100+nf*10+ng;
   for(int p=0;p<(int)src.size();p++){
    const auto&w=src[p];Word sites;
    if(mode==0){
     int a=w[0],b=w[1],c=w[2];sites={a,us[a]->u[b],us[a]->u[c],
      us[a]->u[us[b]->u[w[3]]],us[a]->u[us[c]->u[w[4]]],
      us[a]->u[us[c]->u[w[5]]],us[a]->u[us[c]->u[w[6]]]};
    }else{
     // Separate physical list update, one three-letter body per leaf.
     for(int leaf=0;leaf<4;leaf++){
      int text[3]={w[0],leaf==0?w[1]:w[2],w[leaf+3]};
      array<int,7>deck,next;for(int i=0;i<n;i++)deck[i]=i;
      int emitted[3];for(int t=0;t<3;t++){
       int a=text[t];emitted[t]=deck[a];
       for(int i=0;i<n;i++)next[i]=deck[us[a]->u[i]];deck=next;
      }
      if(leaf==0){sites[0]=emitted[0];sites[1]=emitted[1];sites[3]=emitted[2];}
      else {sites[2]=emitted[1];sites[leaf+3]=emitted[2];}
     }
    }
    joint[{state,p,packed(canonical(sites))}]++;++cases;
   }
  }
 }while(next_permutation(s.begin(),s.begin()+n));
 for(auto &[key,c]:joint){auto[state,p,q]=key;out<<state<<'\t'<<p<<'\t'<<q<<'\t'<<c<<'\n';}
 cerr<<"{\"N\":"<<n<<",\"mode\":"<<mode<<",\"permutations\":"<<perm
 <<",\"legal_factorized_keys\":"<<keys<<",\"key_class_cases\":"<<cases
 <<",\"joint_coefficient_cells\":"<<joint.size()<<",\"seconds\":"
 <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
