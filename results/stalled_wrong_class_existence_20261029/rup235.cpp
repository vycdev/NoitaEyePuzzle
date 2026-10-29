// Independent watched-literal RUP checker; deletions are conservatively ignored.
#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
struct Check {
 vector<vector<int>> C,W; vector<int> val,trail; size_t head=0; bool inconsistent=false;
 explicit Check(int n):W(2*n+2),val(n+1,0){}
 int ix(int x){return 2*abs(x)+(x<0);}
 int value(int x){return val[abs(x)]*(x>0?1:-1);}
 bool setlit(int x){int v=value(x);if(v<0)return false;if(v>0)return true;val[abs(x)]=x>0?1:-1;trail.push_back(x);return true;}
 bool prop(){
  while(head<trail.size()){
   int f=-trail[head++];auto &w=W[ix(f)];size_t i=0;
   while(i<w.size()){
    int ci=w[i];auto &c=C[ci];if(c[0]!=f)swap(c[0],c[1]);
    if(c[0]!=f){cerr<<"bad watch\n";exit(2);}int other=c[1];
    if(value(other)>0){++i;continue;}
    size_t j=2;while(j<c.size() && value(c[j])<0)++j;
    if(j<c.size()) {swap(c[0],c[j]);w[i]=w.back();w.pop_back();W[ix(c[0])].push_back(ci);continue;}
    if(value(other)<0 || !setlit(other))return false;
    ++i;
   }
  }
  return true;
 }
 bool add(vector<int> c){
  sort(c.begin(),c.end());c.erase(unique(c.begin(),c.end()),c.end());
  for(int x:c)if(binary_search(c.begin(),c.end(),-x))return true;
  stable_sort(c.begin(),c.end(),[&](int a,int b){return value(a)>value(b);});
  if(c.empty()){inconsistent=true;return false;}
  if(c.size()==1){if(!setlit(c[0])||!prop()){inconsistent=true;return false;}return true;}
  int id=C.size();C.push_back(c);W[ix(c[0])].push_back(id);W[ix(c[1])].push_back(id);
  if(value(c[0])<0){inconsistent=true;return false;}
  if(value(c[1])<0 && value(c[0])==0){if(!setlit(c[0])||!prop()){inconsistent=true;return false;}}
  return true;
 }
 bool rup(const vector<int>& c){
  if(inconsistent)return true;size_t root=trail.size();bool conflict=false;
  for(int x:c)if(!setlit(-x)){conflict=true;break;}
  if(!conflict)conflict=!prop();
  for(size_t i=root;i<trail.size();i++)val[abs(trail[i])]=0;
  trail.resize(root);head=root;return conflict;
 }
};
int main(int argc,char**argv){
 if(argc!=3){cerr<<"usage: checker cnf proof\n";return 2;}
 ifstream f(argv[1]);if(!f){cerr<<"missing cnf\n";return 2;}string line;int n=0,m=0;bool header=false;vector<vector<int>> base;
 while(getline(f,line)){if(line.empty()||line[0]=='c')continue;if(line[0]=='p'){istringstream s(line);string p,fmt;s>>p>>fmt>>n>>m;if(fmt!="cnf"||n<1||m<0)return 2;header=true;continue;}
  istringstream s(line);int x;vector<int> c;bool done=false;while(s>>x){if(x==0){done=true;break;}if(abs(x)>n)return 2;c.push_back(x);}if(!done)return 2;base.push_back(c);
 }
 if(!header || (int)base.size()!=m)return 2;Check ch(n);for(auto &c:base)ch.add(c);
 ifstream proof(argv[2]);if(!proof){cerr<<"missing proof\n";return 2;}long steps=0,adds=0;bool empty=false;
 while(getline(proof,line)){
  if(line.empty()||line[0]=='c')continue;istringstream s(line);string t;s>>t;if(t=="d")continue;
  vector<int> c;bool done=false;try{size_t k;int x=stoi(t,&k);if(k!=t.size())return 2;if(x==0)done=true;else{if(abs(x)>n)return 2;c.push_back(x);}}catch(...){return 2;}
  int x;while(!done && s>>x){if(!x){done=true;break;}if(abs(x)>n)return 2;c.push_back(x);}if(!done)return 2;
  ++steps;if(!ch.rup(c)){cerr<<"non-RUP step "<<steps<<"\n";return 1;}++adds;ch.add(c);if(c.empty()){empty=true;break;}
 }
 if(!empty){cerr<<"missing empty clause\n";return 1;}cout<<"RUP verified: "<<steps<<" additions\n";return 0;
}
