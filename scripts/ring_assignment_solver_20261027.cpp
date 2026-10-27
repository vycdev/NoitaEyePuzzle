// Synthetic-only exact assignment initializer and language-aware ring refinement.
#include "ring_coverage_definitions.inc"

using Matrix=vector<vector<double>>;
vector<int> hungarian(const Matrix&w){
 int n=w.size();vector<double>u(n+1),v(n+1);vector<int>p(n+1),way(n+1);
 for(int i=1;i<=n;i++){
  p[0]=i;int j0=0;vector<double>mn(n+1,1e100);vector<int>used(n+1);
  do{used[j0]=1;int i0=p[j0],j1=0;double delta=1e100;
   for(int j=1;j<=n;j++)if(!used[j]){double cur=-w[i0-1][j-1]-u[i0]-v[j];if(cur<mn[j]){mn[j]=cur;way[j]=j0;}if(mn[j]<delta){delta=mn[j];j1=j;}}
   for(int j=0;j<=n;j++)if(used[j]){u[p[j]]+=delta;v[j]-=delta;}else mn[j]-=delta;j0=j1;
  }while(p[j0]);
  do{int j1=way[j0];p[j0]=p[j1];j0=j1;}while(j0);
 }
 vector<int>a(n);for(int j=1;j<=n;j++)a[p[j]-1]=j-1;return a;
}
pair<double,vector<int>> independent(const vector<double>&h,int A){
 int n=h.size();double best=-1e100;vector<int>path;
 for(int first=0;first<=1;first++){
  vector<vector<double>>dp(n,vector<double>((A+1)*2,-1e100));vector<vector<int>>prev(n,vector<int>((A+1)*2,-1));
  dp[0][first*2+first]=first*h[0];
  for(int z=1;z<n;z++)for(int k=0;k<=A;k++)for(int b=0;b<2;b++){
   if(b&&(k==0||(z==n-1&&first)))continue;
   for(int q=0;q<2;q++){if(b&&q)continue;double val=dp[z-1][(k-b)*2+q]+b*h[z];if(val>dp[z][k*2+b]){dp[z][k*2+b]=val;prev[z][k*2+b]=q;}}
  }
  for(int b=0;b<2;b++)if(dp[n-1][A*2+b]>best){best=dp[n-1][A*2+b];path.assign(n,0);int k=A,q=b;for(int z=n-1;z>0;z--){path[z]=q;int last=prev[z][k*2+q];k-=q;q=last;}path[0]=first;}
 }return {best,path};
}
State loadstate(string path){State s;ifstream f(path);for(int&z:s.phi)f>>z;for(int&z:s.bank)f>>z;for(int&z:s.x)f>>z;for(int&z:s.y)f>>z;if(!f)throw runtime_error("state parse");return s;}
void statejson(ostream&o,const State&s){o<<"\"phi\":";arr(o,s.phi);o<<",\"bank\":";arr(o,s.bank);o<<",\"x\":";arr(o,s.x);o<<",\"y\":";arr(o,s.y);}
void assignment(Data&d,State initial,bool fixed,double seconds,uint64_t seed,string out){
 double begin=awake(),laptime=0;mt19937_64 rng(seed);Matrix obs(83,vector<double>(83));double total=0;
 for(auto&row:d.body)for(int t=0;t<(int)row.size();t++){double w=exp(-t/25.);obs[row[t]][t%83]+=w;total+=w;}
 auto value=[&](const State&s){double v=0;for(int c=0;c<83;c++)for(int t=0;t<83;t++)v+=obs[c][t]*s.bank[(s.phi[c]+t)%83];return v;};
 auto lap=[&](State&s){double b=awake();Matrix w(83,vector<double>(83));for(int c=0;c<83;c++)for(int y=0;y<83;y++){for(int t=0;t<83;t++)w[c][y]+=obs[c][t]*s.bank[(y+t)%83];if((c==0)!=(y==0))w[c][y]=-1e9;}auto a=hungarian(w);copy(a.begin(),a.end(),s.phi.begin());laptime+=awake()-b;};
 auto dp=[&](State&s){vector<double>h(83);for(int c=0;c<83;c++)for(int t=0;t<83;t++)h[(s.phi[c]+t)%83]+=obs[c][t];auto z=independent(h,d.A);copy(z.second.begin(),z.second.end(),s.bank.begin());};
 State best=initial;best.x.fill(-1);best.y.fill(-1);double bestv=-1e100;uint64_t restarts=0,iters=0;
 do{
  State s=initial;s.x.fill(-1);s.y.fill(-1);
  if(restarts&&!fixed){iota(s.phi.begin(),s.phi.end(),0);shuffle(s.phi.begin()+1,s.phi.end(),rng);dp(s);}
  double before=-1e100;
  for(int j=0;j<(fixed?1:40);j++){lap(s);if(!fixed)dp(s);double val=value(s);iters++;if(val>bestv){bestv=val;best=s;}if(val<=before+1e-9)break;before=val;if(awake()-begin>=seconds)break;}
  restarts++;
 }while(!fixed&&awake()-begin<seconds);
 if(!best.legal(d.A))throw runtime_error("assignment illegal");best.eval(d);vector<vector<int>>tokens;best.eval(d,&tokens);
 ofstream o(out);o<<setprecision(14)<<"{";statejson(o,best);o<<",\"weighted_hits\":"<<bestv<<",\"weighted_total\":"<<total<<",\"weighted_coverage\":"<<bestv/total<<",\"covered\":"<<best.covered<<",\"coverage\":"<<double(best.covered)/d.c.size()<<",\"awake_seconds\":"<<awake()-begin<<",\"lap_seconds\":"<<laptime<<",\"iterations\":"<<iters<<",\"restarts\":"<<restarts<<"}\n";
}
struct Named{State k;array<int,83>map{};double lm=-1e100,objective=-1e100;vector<vector<int>>tokens;};
struct Joint{
 Data&d;vector<float>lm;mt19937_64 rng;double begin,seconds;uint64_t evals=0,props=0;Named best;string mode;
 Joint(Data&dd,string table,uint64_t seed,double sec,string md):d(dd),rng(seed),begin(awake()),seconds(sec),mode(md){ifstream f(table,ios::binary);lm.resize(d.A*d.A*d.A*d.A);f.read((char*)lm.data(),lm.size()*sizeof(float));if(!f)throw runtime_error("table");}
 void eval(Named&s){s.k.eval(d,&s.tokens);s.lm=0;for(auto&row:s.tokens){int h[3]={d.A-1,d.A-1,d.A-1};for(int r:row){int b=r<0?-1:s.map[r];if(b<0){s.lm-=12.;h[0]=h[1]=h[2]=d.A-1;}else{s.lm+=lm[((h[0]*d.A+h[1])*d.A+h[2])*d.A+b];h[0]=h[1];h[1]=h[2];h[2]=b;}}}s.objective=50*s.k.covered+s.lm;evals++;
  if(s.k.covered>best.k.covered||(s.k.covered==best.k.covered&&s.lm>best.lm))best=s;
 }
 bool mutate(Named&s){
  int type=rng()%100;
  if(type<50){int a,b;do{a=rng()%83;}while(!s.k.bank[a]);do{b=rng()%83;}while(!s.k.bank[b]||a==b);swap(s.map[a],s.map[b]);return true;}
  if(mode=="c"&&type<60){int a=1+rng()%82,b=1+rng()%82;if(a==b)return false;swap(s.k.phi[a],s.k.phi[b]);return true;}
  if(mode!="a"&&type<70){int u,v;do{u=rng()%83;}while(!s.k.bank[u]);v=rng()%83;if(s.k.bank[v]||((v+1)%83!=u&&s.k.bank[(v+1)%83])||((v+82)%83!=u&&s.k.bank[(v+82)%83]))return false;s.k.bank[u]=0;s.k.bank[v]=1;s.k.x[v]=s.k.x[u];s.k.y[v]=s.k.y[u];s.k.x[u]=s.k.y[u]=-1;s.map[v]=s.map[u];s.map[u]=-1;return s.k.legal(d.A);}
  int r;do{r=rng()%83;}while(!s.k.bank[r]);int sub=rng()%10,u,v;if(sub==0){s.k.x[r]=s.k.y[r]=-1;return true;}
  if(sub<7&&s.k.x[r]>=0){u=sub%2?s.k.x[r]:s.k.y[r];v=rng()%83;}else{u=rng()%83;v=rng()%83;}if(u==v){s.k.x[r]=s.k.y[r]=-1;return true;}if(u>v)swap(u,v);if(!s.k.pairlegal(r,u,v))return false;s.k.x[r]=u;s.k.y[r]=v;return true;
 }
 void run(Named initial,string out){
  best=initial;best.k.covered=-1;best.lm=-1e100;eval(initial);constexpr int R=12;vector<Named>s(R,initial);array<double,R>T;for(int i=0;i<R;i++)T[i]=.2*pow(200.,double(i)/(R-1));uint64_t sweep=0;double last=awake();
  while(awake()-begin<seconds){
   for(int i=0;i<R;i++)for(int j=0;j<4;j++){Named z=s[i];if(!mutate(z))continue;props++;eval(z);double delta=z.objective-s[i].objective;if(delta>=0||generate_canonical<double,53>(rng)<exp(delta/T[i]))s[i]=z;}
   if(++sweep%8==0)for(int i=(sweep/8)%2;i+1<R;i+=2){double v=(1/T[i]-1/T[i+1])*(s[i+1].objective-s[i].objective);if(v>=0||generate_canonical<double,53>(rng)<exp(v))swap(s[i],s[i+1]);}
   if(sweep%512==0){s[0]=best;s[3]=best;}
   if(awake()-last>=30){cerr<<"joint "<<awake()-begin<<" coverage="<<best.k.covered<<" lm="<<best.lm<<" evals="<<evals<<"\n";last=awake();}
  }
  Named z=best;eval(z);if(!z.k.legal(d.A))throw runtime_error("joint final illegal");
  ofstream o(out);o<<setprecision(14)<<"{";statejson(o,z.k);o<<",\"mapping\":";arr(o,z.map);o<<",\"covered\":"<<z.k.covered<<",\"coverage\":"<<double(z.k.covered)/d.c.size()<<",\"language_score\":"<<z.lm<<",\"objective\":"<<z.objective<<",\"awake_seconds\":"<<awake()-begin<<",\"evaluations\":"<<evals<<",\"proposals\":"<<props<<",\"tokens\":[";
  for(int j=0;j<9;j++){if(j)o<<",";arr(o,z.tokens[j]);}o<<"],\"raw\":[";for(int j=0;j<9;j++){if(j)o<<",";vector<int>row;for(int r:z.tokens[j])row.push_back(r<0?-1:z.map[r]);arr(o,row);}o<<"]}\n";
 }
};
void selftest(){mt19937_64 r(20261027);int count=0;double err=0;for(int n=3;n<=8;n++)for(int j=0;j<20;j++){
 Matrix w(n,vector<double>(n));for(auto&row:w)for(double&x:row)x=int(r()%200)-100;auto a=hungarian(w);double got=0;for(int i=0;i<n;i++)got+=w[i][a[i]];vector<int>p(n);iota(p.begin(),p.end(),0);double want=-1e100;do{double v=0;for(int i=0;i<n;i++)v+=w[i][p[i]];want=max(want,v);}while(next_permutation(p.begin(),p.end()));err=max(err,abs(got-want));
 vector<double>h(n);for(double&x:h)x=int(r()%200)-100;int A=1+r()%(n/2);auto z=independent(h,A);want=-1e100;for(int m=0;m<(1<<n);m++){int k=0;double v=0;bool ok=true;for(int i=0;i<n;i++)if(m>>i&1){k++;v+=h[i];if(m>>((i+1)%n)&1)ok=false;}if(ok&&k==A)want=max(want,v);}err=max(err,abs(z.first-want));count++;
 }if(err>1e-8)throw runtime_error("finite oracle mismatch");cout<<"{\"status\":\"PASS\",\"paired_assignment_cycle_tests\":"<<count<<",\"max_error\":"<<err<<"}\n";}
int main(int argc,char**argv){try{
 Wake wake;if(argc==2&&string(argv[1])=="selftest"){selftest();return 0;}
 string mode=argv[1];if(mode=="assign"){if(argc!=9)throw runtime_error("assign packet A initial fixed seconds seed output");Data d(argv[2],stoi(argv[3]));assignment(d,loadstate(argv[4]),stoi(argv[5]),stod(argv[6]),stoull(argv[7]),argv[8]);}
 else if(mode=="joint"){if(argc!=11)throw runtime_error("joint packet A initial mapping table seconds seed mode output");Data d(argv[2],stoi(argv[3]));Named s;s.k=loadstate(argv[4]);ifstream f(argv[5]);for(int&x:s.map)f>>x;if(!f)throw runtime_error("mapping");Joint j(d,argv[6],stoull(argv[8]),stod(argv[7]),argv[9]);j.run(s,argv[10]);}
 else throw runtime_error("mode");return 0;
}catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
