// Independent full-tuple reference: physical decks, no selector inference, no trie.
#include <vector>
#include <array>
#include <fstream>
#include <string>
#include <algorithm>
using namespace std;
int main(int argc,char **argv){
 if(argc!=4)return 2;
 using P=array<int,83>;vector<array<array<P,2>,41>> menu;
 ifstream g(argv[1]);int ng;g>>ng;menu.resize(ng);for(auto &c:menu){string id;g>>id;for(auto &a:c)for(auto &u:a)for(int &x:u)g>>x;}
 ifstream in(argv[2]);int nc,cell,lo,A,nb;in>>nc>>cell>>lo>>A>>nb;if(nc!=1||A>8)return 3;
 vector<vector<int>> S(nb);for(auto &s:S){int len;in>>len;s.resize(len);for(int &x:s)in>>x;}
 ofstream out(argv[3]);out<<"[";bool comma=false;
 for(int alpha=1;alpha<83;alpha++)for(int beta=0;beta<83;beta++)for(int mask=0;mask<(1<<max(0,A-3));mask++){
  bool good=true;int maximum=-1;
  for(auto &s:S){P deck;for(int x=0;x<83;x++)deck[x]=(alpha*x+beta)%83;
   for(int face:s){int a=0;while(a<A&&deck[2*a]!=face)a++;if(a==A){good=false;break;}maximum=max(maximum,a);
    int bit=a<3?0:(mask>>(a-3))&1;P old=deck;
    for(int x=0;x<83;x++)deck[x]=old[menu[cell][a][bit][x]];
   }if(!good)break;
  }
  if(good&&maximum==A-1){if(comma)out<<",";comma=true;out<<"["<<alpha<<","<<beta<<","<<mask<<"]";}
 }out<<"]\n";
}
