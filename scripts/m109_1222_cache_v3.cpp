// Exact chronological puzzle search with partial naming and derived replay cache.
#define main unused_atlas_check_main
#include "m109_1222_atlas_check.cpp"
#undef main
#include <chrono>
#include <fstream>
#include <sstream>
#include <set>
#include <stdexcept>
struct Search {
 vector<int> ct,cl,bs,ts,loc,crib,keys,alphabet,held;vector<vector<int>> neq;
 vector<array<int,83>> tab;array<int,83> sig,pos;vector<int> ca,cz,pt,answer;array<int,83> ansSig;
 chrono::steady_clock::time_point end;long nodes=0;int maxdepth=0,kind=0,shift=0,step=1,index=2,law=0,ansKey=-1;bool enumeration=false;set<string> solutions;
 void check(){if(chrono::steady_clock::now()>=end)throw runtime_error("CAP");}
 bool active(int a){return kind==0?string("jqxz").find(char('a'+a))!=string::npos:kind==1?a%8==0:kind==2?a%2==1:a==26;}
 bool dfs(int idx,const array<int,83>&D,int key){
  if((++nodes&127)==0)check();maxdepth=max(maxdepth,idx);
  if(idx==(int)ct.size()){
   string s=to_string(key)+"|";for(int a:pt)s+=to_string(a)+",";
   if(enumeration){solutions.insert(s);return false;}
   answer=pt;ansKey=key;ansSig=sig;set<int>used;for(int a:sig)if(a>=0)used.insert(a);int g=0;for(int z=0;z<83;z++)if(ansSig[z]<0){while(used.count(g))g++;ansSig[z]=g;used.insert(g);}return true;
  }
  int c=cl[idx],glyph=ct[idx];bool fresh=ca[c]<0;vector<int> aa=fresh?alphabet:vector<int>{ca[c]};
  for(int a:aa){
   if(crib[idx]>=0&&crib[idx]!=a)continue;bool bad=false;if(fresh)for(int v:neq[c])if(ca[v]==a){bad=true;break;}if(bad)continue;
   int q=0;if(loc[idx]>0){int p=pt[idx-1]%3,r=loc[idx]>=2?pt[idx-2]%3:0;q=(p+2*r+(law==0?p*r:r*r))%3;}
   int z=fresh?tab[loc[idx]][3*a+q]:cz[c],y=D[z];if((sig[y]>=0&&sig[y]!=glyph)||(pos[glyph]>=0&&pos[glyph]!=y))continue;
   bool ns=sig[y]<0;if(ns){sig[y]=glyph;pos[glyph]=y;}if(fresh){ca[c]=a;cz[c]=z;}pt[idx]=a;
   array<int,83>E;int x=(3*a+7*key)%83,w=(5*a+11*key+1)%83;bool hit=active(a);
   for(int v=0;v<83;v++){int u=hit&&v==x?w:hit&&v==w?x:v;E[v]=D[(u+step)%83];}
   if(idx+1<(int)ct.size()&&bs[idx+1]!=bs[idx])for(int v=0;v<83;v++)E[v]=(v+shift)%83;
   if(dfs(idx+1,E,key))return true;
   if(fresh){ca[c]=-1;cz[c]=-1;}if(ns){sig[y]=-1;pos[glyph]=-1;}
  }
  return false;
 }
 bool solve(int key){
  check();sig.fill(-1);pos.fill(-1);if(!held.empty())for(int z=0;z<83;z++){sig[z]=held[z];pos[held[z]]=z;}
  ca.assign(1027,-1);cz.assign(1027,-1);pt.assign(ct.size(),-1);tab.resize(140);for(int t=0;t<140;t++){auto p=perm(index,key,t);copy(p.begin(),p.end(),tab[t].begin());}
  array<int,83>D;for(int v=0;v<83;v++)D[v]=(v+shift)%83;return dfs(0,D,key);
 }
};
vector<int> vec(istream&in){int n;in>>n;vector<int>x(n);for(int&v:x)in>>v;return x;}
void arr(ostream&o,const vector<int>&v){o<<'[';for(int j=0;j<(int)v.size();j++){if(j)o<<',';o<<v[j];}o<<']';}
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);Search s;double cap;int B;in>>cap>>s.kind>>s.shift>>s.step>>s.index>>s.law>>s.enumeration>>B;vector<int>lengths;
 for(int b=0;b<B;b++){auto v=vec(in);lengths.push_back(v.size());for(int t=0;t<(int)v.size();t++){s.ct.push_back(v[t]);s.bs.push_back(b);s.ts.push_back(t);int al[9]={54,57,60,50,52,54,56,58,60};int origin=t>=al[b]?al[b]:t>=36?36:t>=28?28:0;s.loc.push_back(t-origin);}}
 s.cl=vec(in);s.crib=vec(in);s.keys=vec(in);s.alphabet=vec(in);s.held=vec(in);s.neq.resize(1027);int n;in>>n;for(int j=0;j<n;j++){int a,b;in>>a>>b;s.neq[a].push_back(b);s.neq[b].push_back(a);}if(!in||s.cl.size()!=s.ct.size()||s.crib.size()!=s.ct.size())return 3;
 auto start=chrono::steady_clock::now();s.end=start+chrono::milliseconds((long)(1000*cap));string status="UNSAT";int attempted=0;
 try{for(int k:s.keys){attempted++;if(s.solve(k)){status="SAT";break;}}}catch(runtime_error&){status="CAPPED";}
 ofstream out(argv[2]);out.precision(15);out<<"{\"status\":\""<<status<<"\",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"nodes\":"<<s.nodes<<",\"max_depth\":"<<s.maxdepth<<",\"orientations_tested\":"<<attempted;
 if(status=="SAT"){out<<",\"key\":"<<s.ansKey<<",\"sigma\":[";for(int z=0;z<83;z++){if(z)out<<',';out<<s.ansSig[z];}out<<"],\"plaintext\":[";int off=0;for(int b=0;b<B;b++){if(b)out<<',';vector<int>r(s.answer.begin()+off,s.answer.begin()+off+lengths[b]);arr(out,r);off+=lengths[b];}out<<']';}
 if(s.enumeration){out<<",\"projected_solutions\":[";bool first=true;for(auto&v:s.solutions){if(!first)out<<',';first=false;out<<'"'<<v<<'"';}out<<']';}out<<"}\n";
}
