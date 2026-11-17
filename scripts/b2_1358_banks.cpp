// Input-only row banks and a separate answer-side diagnostic for practice decks.
#define RP1348_LIBRARY
#include "rp1348_names.cpp"
#include <set>
#include <iomanip>
using Bank=vector<set<vector<int>>>;
vector<int> conj(vector<int> p,int x,int y){
 swap(p[x],p[y]);for(int&v:p){if(v==x)v=y;else if(v==y)v=x;}return p;
}
int distance_defect(const vector<int>&p,const vector<int>&q){
 vector<int>inv(n),z(n),seen(n);for(int i=0;i<n;++i)inv[p[i]]=i;
 for(int i=0;i<n;++i)z[i]=inv[q[i]];int cycles=0;
 for(int i=0;i<n;++i)if(!seen[i]){++cycles;for(int k=i;!seen[k];k=z[k])seen[k]=1;}
 return n-cycles;
}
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
void savebank(string path,const Bank&banks){
 ofstream f(path);f<<n<<' '<<a<<'\n';for(auto&bank:banks){f<<bank.size()<<'\n';for(auto&row:bank){for(int v:row)f<<v<<' ';f<<'\n';}}
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 // build packet lm pool output depth degenerate(0/1) receipt
 if(argc<2)return 1;string mode=argv[1];
 if(mode=="build"){
  if(argc!=10)return 2;load_rowpool_packet(argv[2],argv[3]);
  ifstream f(argv[4]);int count;f>>count;Bank base(a),banks(a);
  for(int k=0;k<count;++k)for(int j=0;j<a;++j){vector<int>row(n);for(int&v:row)f>>v;base[j].insert(row);}if(!f)return 3;
  banks=base;int depth=stoi(argv[6]);
  for(int d=0;d<depth;++d){Bank next=banks;
   for(int j=1;j<a;++j)for(auto&row:banks[j])for(int x=0;x<n;++x)for(int y=x+1;y<n;++y){auto q=conj(row,x,y);if(rowlegal(q,j))next[j].insert(q);}banks.swap(next);
  }
  auto univ=universe();vector<int>legalcounts(a),basecounts(a);vector<int>degenerate;
  for(int j=0;j<a;++j){basecounts[j]=banks[j].size();for(auto&row:univ)if((j||row==univ.back())&&rowlegal(row,j))++legalcounts[j];}
  // row zero is fixed identity, regardless of lexical order of the universe.
  legalcounts[0]=1;
  if(stoi(argv[7]))for(int j=1;j<a;++j)if(banks[j].size()<20){
   degenerate.push_back(j);set<vector<int>>extra;
   for(auto&row:univ)if(rowlegal(row,j)){
    bool ok=false;for(auto&p:base[j]){int d=distance_defect(p,row);if(d==0||d==2){ok=true;break;}}
    if(ok){extra.insert(row);if(extra.size()==1000)break;}
   }
   banks[j].insert(extra.begin(),extra.end());
  }
  savebank(argv[5],banks);
  ofstream out(argv[8]);out<<"{\"counts\":[";for(int j=0;j<a;++j){if(j)out<<',';out<<banks[j].size();}
  out<<"],\"base_counts\":[";for(int j=0;j<a;++j){if(j)out<<',';out<<basecounts[j];}
  out<<"],\"legal_counts\":[";for(int j=0;j<a;++j){if(j)out<<',';out<<legalcounts[j];}
  out<<"],\"degenerate_letters\":[";for(int i=0;i<int(degenerate.size());++i){if(i)out<<',';out<<degenerate[i];}
  out<<"],\"unrestricted_defect02_count\":"<<univ.size()<<"}\n";
  // The explicit final argument names an independently serialized one-step bank.
  if(string(argv[9])!="-"){
   Bank one=base;for(int j=1;j<a;++j)for(auto&row:base[j])for(int x=0;x<n;++x)for(int y=x+1;y<n;++y){auto q=conj(row,x,y);if(rowlegal(q,j))one[j].insert(q);}savebank(argv[9],one);
  }
  return 0;
 }
 // grade: answer-side packet (full plaintext and key), bank, receipt.
 if(mode=="grade"){
  if(argc!=5)return 4;ifstream f(argv[2]);f>>n>>a>>m;rs.resize(a);for(int&v:rs)f>>v;
  vector<int>q(n);for(int&v:q)f>>v;vector<vector<int>>T(a,vector<int>(n));for(auto&r:T)for(int&v:r)f>>v;
  vector<vector<int>>pt(m),cipher(m);for(int b=0;b<m;++b){int z;f>>z;pt[b].resize(z);cipher[b].resize(z);for(int&v:pt[b])f>>v;for(int&v:cipher[b])f>>v;}if(!f)return 5;
  ifstream bf(argv[3]);int nn,aa;bf>>nn>>aa;if(nn!=n||aa!=a)return 6;
  Bank banks(a);for(auto&b:banks){int z;bf>>z;while(z--){vector<int>r(n);for(int&v:r)bf>>v;b.insert(r);}}if(!bf)return 7;
  auto equiv=[&](int j,const vector<int>&row){
   for(int b=0;b<m;++b){auto d=q;vector<int>nd(n);for(int t=0;t<int(pt[b].size());++t){int x=pt[b][t];if(d[rs[x]]!=cipher[b][t])return false;const auto&r=x==j?row:T[x];for(int z=0;z<n;++z)nd[z]=d[(r[z]+1)%n];d.swap(nd);}}return true;
  };
  auto uni=universe();ofstream out(argv[4]);out<<setprecision(17)<<"{\"rows\":[";int coverage=0;
  for(int j=1;j<a;++j){int total=0,eq=0;bool covered=false;for(auto&r:banks[j])if(equiv(j,r)){covered=true;break;}
   for(auto&r:uni)if(rowlegal(r,j)){++total;if(equiv(j,r))++eq;}
   long double miss=1.;int k=banks[j].size();for(int z=0;z<k;++z)miss*=max(0.,double(total-eq-z))/double(total-z);
   if(j>1)out<<',';out<<"{\"letter\":"<<j<<",\"bank_size\":"<<k<<",\"legal_rows\":"<<total<<",\"equivalent_legal_rows\":"<<eq<<",\"covered\":"<<(covered?"true":"false")<<",\"random_exact_probability\":"<<double(k)/total<<",\"random_equivalent_probability\":"<<double(1-miss)<<'}';coverage+=covered;
  }
  out<<"],\"coverage\":"<<coverage<<",\"diagnostic_only\":true}\n";return 0;
 }
 return 8;
}
