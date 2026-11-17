// Answer-side synthetic-puzzle measurements only. Never called by search.
// The frozen builder still generates the recombination banks independently.
#define RP1348_LIBRARY
#include "../../scripts/rp1348_names.cpp"
#include <set>
#include <iomanip>
#include <unordered_map>
#include <queue>
// Complete defect-zero/two universe, same finite set as the frozen1358 grader.
vector<vector<int>> universe(){
 set<vector<int>>all;vector<int>p(n);iota(p.begin(),p.end(),0);all.insert(p);
 for(int i=0;i<n;++i)for(int j=i+1;j<n;++j)for(int k=j+1;k<n;++k){
  auto q=p;q[i]=j;q[j]=k;q[k]=i;all.insert(q);q[i]=k;q[k]=j;q[j]=i;all.insert(q);
 }
 for(int i=0;i<n;++i)for(int j=i+1;j<n;++j)for(int k=j+1;k<n;++k)for(int l=k+1;l<n;++l){
  auto q=p;swap(q[i],q[j]);swap(q[k],q[l]);all.insert(q);
  q=p;swap(q[i],q[k]);swap(q[j],q[l]);all.insert(q);
  q=p;swap(q[i],q[l]);swap(q[j],q[k]);all.insert(q);
 }
 return {all.begin(),all.end()};
}
string encode(const vector<int>&r){return string(r.begin(),r.end());}
vector<int> decode(const string&r){return vector<int>(r.begin(),r.end());}
string fastconj(const string&s,int x,int y,const vector<int>&inv){
 string z=s;swap(z[x],z[y]);
 auto tau=[&](int v){return v==x?y:v==y?x:v;};
 swap(z[tau(inv[x])],z[tau(inv[y])]);return z;
}
vector<set<string>> loadbank(const string&path){
 ifstream f(path);int nn,aa;f>>nn>>aa;if(nn!=n||aa!=a)throw runtime_error("BANK_GEOMETRY");
 vector<set<string>>out(a);for(auto&b:out){int z;f>>z;while(z--){vector<int>r(n);for(int&v:r)f>>v;b.insert(encode(r));}}
 if(!f)throw runtime_error("BANK_READ");return out;
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 // full answer packet, six-row pool, frozen d1, frozen d2, output
 if(argc!=6)return 1;ifstream f(argv[1]);f>>n>>a>>m;rs.resize(a);for(int&v:rs)f>>v;
 vector<int>q(n);for(int&v:q)f>>v;vector<vector<int>>T(a,vector<int>(n));for(auto&r:T)for(int&v:r)f>>v;
 vector<vector<int>>pt(m),cipher(m);for(int b=0;b<m;++b){int z;f>>z;pt[b].resize(z);cipher[b].resize(z);for(int&v:pt[b])f>>v;for(int&v:cipher[b])f>>v;}if(!f)return 2;
 ifstream pf(argv[2]);int count;pf>>count;vector<set<string>>base(a);
 for(int z=0;z<count;++z)for(int j=0;j<a;++j){vector<int>r(n);for(int&v:r)pf>>v;base[j].insert(encode(r));}if(!pf)return 3;
 auto one=loadbank(argv[3]),two=loadbank(argv[4]);auto uni=universe();
 int conjugation_checks=0;
 // Direct tau(p(tau(i))) is independent of the constant-time update above.
 for(int sample=0;sample<40;++sample){
  string s=encode(uni[sample*(uni.size()-1)/39]);vector<int>inv(n);
  for(int i=0;i<n;++i)inv[int(s[i])]=i;
  for(int x=0;x<n;++x)for(int y=x+1;y<n;++y){
   auto tau=[&](int v){return v==x?y:v==y?x:v;};string expected(n,0);
   for(int i=0;i<n;++i)expected[i]=tau(s[tau(i)]);
   if(expected!=fastconj(s,x,y,inv))throw runtime_error("CONJUGATION_DEFINITION_MISMATCH");
   if(s[x]==x&&s[y]==y&&expected!=s)throw runtime_error("FIXED_POINT_SKIP_MISMATCH");
   ++conjugation_checks;
  }
 }
 auto equiv=[&](int j,const vector<int>&row){
  for(int b=0;b<m;++b){auto d=q;vector<int>nd(n);for(int t=0;t<int(pt[b].size());++t){int x=pt[b][t];if(d[rs[x]]!=cipher[b][t])return false;const auto&r=x==j?row:T[x];for(int z=0;z<n;++z)nd[z]=d[(r[z]+1)%n];d.swap(nd);}}return true;
 };
 ofstream out(argv[5]);out<<setprecision(17)<<"{\"diagnostic_only\":true,\"conjugation_checks\":"<<conjugation_checks<<",\"rows\":[";
 for(int j=1;j<a;++j){
  vector<string>legalrows;vector<bool>eq;unordered_map<string,int>idx;
  int equivalent_count=0;for(auto&r:uni)if(rowlegal(r,j)){
   auto s=encode(r);idx[s]=legalrows.size();legalrows.push_back(s);bool e=equiv(j,r);eq.push_back(e);equivalent_count+=e;
  }
  int N=legalrows.size();vector<int>dist(N,-1);queue<int>todo;
  for(auto&s:base[j]){int v=idx.at(s);dist[v]=0;todo.push(v);}
  // BFS gives the minimum number of legal position-transposition conjugations.
  // Different cycle types remain disconnected and are explicitly reported.
  while(!todo.empty()){
   int u=todo.front();todo.pop();const string s=legalrows[u];
   vector<int> inv(n);for(int z=0;z<n;++z)inv[int(s[z])]=z;
   for(int x=0;x<n;++x)for(int y=x+1;y<n;++y){
    if(s[x]==x&&s[y]==y)continue; // Both fixed: conjugation is unchanged.
    string z=fastconj(s,x,y,inv);
    auto it=idx.find(z);if(it!=idx.end()&&dist[it->second]<0){dist[it->second]=dist[u]+1;todo.push(it->second);}
   }
  }
  int sizes[4]={},exact[4]={};bool cov[4]={};int mind=-1,planted=dist[idx.at(encode(T[j]))];
  for(int z=0;z<N;++z){
   if(eq[z]&&dist[z]>=0&&(mind<0||dist[z]<mind))mind=dist[z];
   for(int d=0;d<4;++d)if(dist[z]>=0&&dist[z]<=d){++sizes[d];cov[d]|=eq[z];if(legalrows[z]==encode(T[j]))exact[d]=1;}
  }
  for(int d=0;d<2;++d){auto&b=d?two[j]:one[j];for(auto&s:b)if(!idx.count(s))throw runtime_error("ILLEGAL_FROZEN_BANK");}
  set<string>bfcheck;for(int z=0;z<N;++z)if(dist[z]>=0&&dist[z]<=1)bfcheck.insert(legalrows[z]);if(bfcheck!=one[j])throw runtime_error("ONE_STEP_BFS_MISMATCH");
  auto probability=[&](int k){long double miss=1.;for(int z=0;z<k;++z)miss*=max(0.,double(N-equivalent_count-z))/double(N-z);return double(1-miss);};
  auto bankcov=[&](const set<string>&b){for(auto&s:b)if(eq[idx.at(s)])return true;return false;};
  if(j>1)out<<',';out<<"{\"letter\":"<<j<<",\"legal_rows\":"<<N<<",\"equivalent_legal_rows\":"<<equivalent_count<<",\"minimum_equivalent_conjugations\":"<<mind<<",\"minimum_planted_conjugations\":"<<planted<<",\"depth_sizes\":[";
  for(int d=0;d<4;++d){if(d)out<<',';out<<sizes[d];}out<<"],\"depth_coverage\":[";
  for(int d=0;d<4;++d){if(d)out<<',';out<<(cov[d]?"true":"false");}out<<"],\"exact_planted_depth_coverage\":[";
  for(int d=0;d<4;++d){if(d)out<<',';out<<(exact[d]?"true":"false");}out<<"],\"random_depth_expected\":[";
  for(int d=0;d<4;++d){if(d)out<<',';out<<probability(sizes[d]);}
  out<<"],\"one_size\":"<<one[j].size()<<",\"two_size\":"<<two[j].size()<<",\"one_covered\":"<<(bankcov(one[j])?"true":"false")<<",\"two_covered\":"<<(bankcov(two[j])?"true":"false")<<",\"two_exact_planted\":"<<(two[j].count(encode(T[j]))?"true":"false")<<",\"random_one\":"<<probability(one[j].size())<<",\"random_two\":"<<probability(two[j].size())<<'}';
 }
 out<<"]}\n";
 return 0;
}
