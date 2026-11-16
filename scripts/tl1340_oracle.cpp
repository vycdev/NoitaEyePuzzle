// Independent finite checks for synthetic L1249 card puzzles.
#define main tl1340_search_main
#include "tl1340_solver.cpp"
#undef main
#include <map>
bool legalrow(const vector<int>&t,int j,const vector<int>&rs){
 int n=t.size();if(j==0){for(int r=0;r<n;++r)if(t[r]!=r)return false;}
 vector<char>seen(n,0);vector<int>cycles;
 for(int r=0;r<n;++r)if(!seen[r]){int size=0,v=r;while(!seen[v]){seen[v]=1;v=t[v];++size;}if(size>1)cycles.push_back(size);}
 sort(cycles.begin(),cycles.end());
 if(!(cycles.empty()||cycles==vector<int>{3}||cycles==vector<int>{2,2}))return false;
 for(int r:rs)if((t[r]+1)%n==rs[j])return false;return true;
}
int main(int argc,char**argv){
 assert(argc==4);string mode=argv[1];auto start=chrono::steady_clock::now();
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 if(mode=="extend"){
  ifstream in(argv[2]);int n,a,count;in>>n>>a>>count;vector<int>rs(a);for(int&r:rs)in>>r;
  int yes=0,no=0;uint64_t ops=0;
  for(int test=0;test<count;++test){int j,expected;in>>j>>expected;vector<int>q(n);for(int&v:q)in>>v;
   Solver s;s.n=n;s.a=a;s.full=(Mask(1)<<n)-1;s.readers=rs;s.cap=10000;s.start=start;
   s.adj.resize(a);s.d.assign(a*2*n,s.full);s.dirty.assign(a,0);bool ok=true;
   for(int x=0;x<a;++x){s.schedule(x);for(int r:rs)if(x)ok=s.reduce(s.ix(x,r),s.full&~(Mask(1)<<rs[x]))&&ok;}
   for(int r=0;r<n;++r)ok=s.assign(0,r,(r+1)%n)&&ok;
   for(int r=0;r<n;++r)if(q[r]>=0)ok=s.assign(j,r,(q[r]+1)%n)&&ok;
   if(ok)ok=s.propagate();assert(ok==bool(expected));if(ok)++yes;else ++no;ops+=s.propops;
  }
  assert(in);ofstream out(argv[3]);out<<"{\"status\":\"PASS\",\"partials\":"<<count<<",\"extendable\":"<<yes<<",\"inconsistent\":"<<no<<",\"propagator_operations\":"<<ops<<"}\n";return 0;
 }
 assert(mode=="brute"||mode=="mirror");Solver s;s.start=start;s.out=string(argv[3])+".unused";s.read(argv[2]);
 if(mode=="mirror"){
  assert(s.propagate());uint64_t checked=0;
  for(int p=0;p<int(s.adj.size());++p)for(int r=0;r<s.n;++r)for(int c=0;c<s.n;++c){
   assert(bool(s.d[s.ix(p,r)]&(Mask(1)<<c))==bool(s.d[s.ix(p,c,true)]&(Mask(1)<<r)));++checked;
  }
  ofstream out(argv[3]);out<<"{\"status\":\"PASS\",\"forward_inverse_pairs\":"<<checked<<"}\n";return 0;
 }
 int n=s.n,a=s.a;vector<vector<vector<int>>>rows(a);vector<int>p(n);iota(p.begin(),p.end(),0);
 do{for(int j=0;j<a;++j)if(legalrow(p,j,s.readers))rows[j].push_back(p);}while(next_permutation(p.begin(),p.end()));
 vector<vector<int>>T(a);vector<vector<int>>solutions;uint64_t rowtuples=0,namingtrials=0;
 auto movego=[&](auto&&self,int j)->void{
  if(j<a){for(auto&t:rows[j]){T[j]=t;self(self,j+1);}return;}
  ++rowtuples;vector<int>q(n);iota(q.begin(),q.end(),0);
  do{++namingtrials;bool ok=true;
   vector<vector<int>>decks(s.cr.size(),q);
   for(auto e:s.events){auto&d=decks[e.b];if(d[s.readers[e.x]]!=e.y){ok=false;break;}
    auto before=d;for(int r=0;r<n;++r)d[r]=before[(T[e.x][r]+1)%n];}
   if(ok){vector<int>flat;for(auto&t:T)for(int v:t)flat.push_back((v+1)%n);flat.insert(flat.end(),q.begin(),q.end());solutions.push_back(flat);}
  }while(next_permutation(q.begin(),q.end()));
 };
 movego(movego,0);
 ofstream out(argv[3]);out<<"{\"status\":\"PASS\",\"row_tuples\":"<<rowtuples<<",\"naming_trials\":"<<namingtrials<<",\"solutions\":[";
 for(size_t i=0;i<solutions.size();++i){if(i)out<<',';out<<'[';for(size_t j=0;j<solutions[i].size();++j){if(j)out<<',';out<<solutions[i][j];}out<<']';}out<<"]}\n";
}
