#include <set>
#define LP1180_LIBRARY
#include "lp1180_solver.cpp"
#undef main
int main(int argc,char** argv){
 ofstream out(argv[1]);out<<"{\"status\":\"PASS\",\"cases\":[";mt19937 rng(1180001886);
 for(int i=0;i<24;i++){
  LP en;en.N=5+i%2;en.A=2+i%2;en.key.P=3;en.stepset={1,2};en.deadline=chrono::steady_clock::now()+chrono::seconds(60);en.ct=vector<vector<int>>(2,vector<int>(4));en.crib=en.ct;en.text=en.ct;en.enumerate=true;
  for(int b=0;b<2;b++)for(int j=0;j<3;j++){vector<int> pp(en.N);iota(pp.begin(),pp.end(),0);shuffle(pp.begin(),pp.end(),rng);for(int a=0;a<en.A;a++)en.maps[b][0][j][a]=pp[a];}
  vector<int> sig(en.N);iota(sig.begin(),sig.end(),0);shuffle(sig.begin(),sig.end(),rng);vector<int> ss(en.A);for(int& s:ss)s=1+rng()%2;
  for(int b=0;b<2;b++){int j=0;for(int t=0;t<4;t++){int a=rng()%en.A;en.ct[b][t]=sig[en.maps[b][0][j][a]];en.crib[b][t]=rng()%3==0?a:-1;j=(j+ss[a])%3;}}
  set<string> direct,actual;
  auto label=[&](const vector<int>& q,const vector<int>& s,const vector<vector<int>>& pt){ostringstream os;for(int v:q)os<<v<<',';os<<'|';for(int v:s)os<<v<<',';os<<'|';for(auto& r:pt)for(int v:r)os<<v;return os.str();};
  vector<int> q(en.N);iota(q.begin(),q.end(),0);
  do{for(int mask=0;mask<(1<<en.A);mask++){
   vector<int> s(en.A);for(int a=0;a<en.A;a++)s[a]=1+(mask>>a&1);auto pt=en.ct;bool ok=true;
   for(int b=0;b<2;b++){int j=0;for(int t=0;t<4;t++){int a=0;while(a<en.A&&en.maps[b][0][j][a]!=q[en.ct[b][t]])a++;if(a==en.A||(en.crib[b][t]>=0&&en.crib[b][t]!=a)){ok=false;break;}pt[b][t]=a;j=(j+s[a])%3;}if(!ok)break;}
   if(ok)direct.insert(label(q,s,pt));
  }}while(next_permutation(q.begin(),q.end()));
  en.q.fill(-1);en.owner.fill(-1);en.steps.fill(-1);en.dfs(0,0,0);
  for(const auto& str:en.allsolutions){istringstream is(str);vector<int> p(en.N),s(en.A);char c;for(int& v:p)is>>v>>c;is>>c;for(int& v:s)is>>v>>c;is>>c;vector<vector<int>> pt(2,vector<int>(4));for(auto& r:pt)for(int& v:r){char z;is>>z;v=z-'0';}
   vector<int> freeg,unused;for(int g=0;g<en.N;g++)if(p[g]<0)freeg.push_back(g);for(int x=0;x<en.N;x++)if(find(p.begin(),p.end(),x)==p.end())unused.push_back(x);
   do{auto qq=p;for(int k=0;k<(int)freeg.size();k++)qq[freeg[k]]=unused[k];for(int mask=0;mask<(1<<en.A);mask++){auto st=s;bool ok=true;for(int a=0;a<en.A;a++){int v=1+(mask>>a&1);if(st[a]<0)st[a]=v;else if(st[a]!=v)ok=false;}if(ok)actual.insert(label(qq,st,pt));}}while(next_permutation(unused.begin(),unused.end()));
  }
  if(direct!=actual){cerr<<i<<" direct "<<direct.size()<<" actual "<<actual.size()<<endl;return 10;}if(i)out<<',';out<<"{\"case\":"<<i<<",\"all_keys\":"<<tgamma(en.N+1)*(1<<en.A)<<",\"complete_witnesses\":"<<direct.size()<<",\"same_keyset\":true}";
 }
 Engine en;Dom d;for(int g=0;g<83;g++)d[g]=Bits(1)<<g;d[1]=1;array<int,83> q;if(en.match(d,q))return 11;
 out<<"],\"no_injectivity_mutant_caught\":true}\n";
}
