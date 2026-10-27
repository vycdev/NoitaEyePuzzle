// Ciphertext-only coordinates, followed by independent substitution search.
#define main frozen_screen_main
#include "near_class_cycle_screen_20261026.cpp"
#undef main
#include <cstdint>

struct Data {
 int A; vector<int>c,t,b,start,end; array<vector<int>,83>ids; vector<float>lm;
 Data(string path,int a):A(a){
  ifstream f(path);int n,m;f>>n>>m;if(n!=83||m!=9)throw runtime_error("packet");
  for(int j=0;j<m;j++){int size,k;f>>size>>k;int lo=c.size();
   for(int z=0;z<size;z++){int v;f>>v;if(v<0||v>=83)throw runtime_error("label");ids[v].push_back(c.size());c.push_back(v);t.push_back(z);b.push_back(j);start.push_back(lo);end.push_back(lo+size);}}
  if(!f)throw runtime_error("parse");
 }
};
struct Concentration {
 array<int,83>phi{},bank{};array<double,83>h{};double score=0;int mode=0;
 double weight(int t)const{return mode?1.+4.*exp(-t/25.):1.;}
 double term(int z)const{return h[z]*bank[z]+.001*h[z]*h[z];}
 void rebuild(const Data&d){h.fill(0);for(int i=0;i<(int)d.c.size();i++)h[(phi[d.c[i]]+d.t[i])%83]+=weight(d.t[i]);score=0;for(int z=0;z<83;z++)score+=term(z);}
 void init(const Data&d,mt19937_64&r,int md){mode=md;iota(phi.begin(),phi.end(),0);shuffle(phi.begin()+1,phi.end(),r);bank.fill(0);
  vector<int>coords(83);iota(coords.begin(),coords.end(),0);int used=0;
  do{used=0;bank.fill(0);shuffle(coords.begin(),coords.end(),r);for(int z:coords)if(!bank[(z+1)%83]&&!bank[(z+82)%83]){bank[z]=1;if(++used==d.A)break;}}while(used<d.A);rebuild(d);
 }
 bool legal(const Data&d)const{set<int>s(phi.begin(),phi.end());int used=0;for(int z=0;z<83;z++){used+=bank[z];if(bank[z]&&bank[(z+1)%83])return false;}return s.size()==83&&phi[0]==0&&used==d.A;}
 bool step(const Data&d,mt19937_64&r,double temp){
  auto pick=[&](int n){return int(r()%n);};int type=pick(100),a,b;array<double,83>delta{};array<int,83>marked{};vector<int>affected;
  if(type<75){a=1+pick(82);do{b=1+pick(82);}while(a==b);
   auto move=[&](int label,int from,int to){for(int i:d.ids[label]){int x=(from+d.t[i])%83,y=(to+d.t[i])%83;delta[x]-=weight(d.t[i]);delta[y]+=weight(d.t[i]);if(!marked[x]++){affected.push_back(x);}if(!marked[y]++){affected.push_back(y);}}};
   move(a,phi[a],phi[b]);move(b,phi[b],phi[a]);
  }else{do{a=pick(83);}while(!bank[a]);b=pick(83);if(bank[b]||(b+1)%83!=a&&bank[(b+1)%83]||(b+82)%83!=a&&bank[(b+82)%83])return false;affected={a,b};}
  double before=0;for(int z:affected)before+=term(z);
  if(type<75){swap(phi[a],phi[b]);for(int z:affected)h[z]+=delta[z];}else swap(bank[a],bank[b]);
  double after=0;for(int z:affected)after+=term(z);double change=after-before;
  bool yes=change>=0||generate_canonical<double,53>(r)<exp(change/temp);
  if(yes)score+=change;else if(type<75){swap(phi[a],phi[b]);for(int z:affected)h[z]-=delta[z];}else swap(bank[a],bank[b]);
  return yes;
 }
};
void concentration(Data&d,double seconds,uint64_t seed,string out,int mode){
 double begin=awake();mt19937_64 r(seed);constexpr int R=16;vector<Concentration>s(R);array<double,R>temp{};
 for(int i=0;i<R;i++){s[i].init(d,r,mode);temp[i]=.3*pow(100.,double(i)/(R-1));}
 Concentration best=s[0];uint64_t moves=0,accepts=0,swaps=0,sweep=0;double err=0,last=begin;
 auto output=[&](string path){auto h=best.h;double n=accumulate(h.begin(),h.end(),0.),covered=0,ic=0,entropy=0;int support=0;
  for(int z=0;z<83;z++){covered+=h[z]*best.bank[z];ic+=h[z]*(h[z]-1);if(h[z]>1e-8){support++;double p=h[z]/n;entropy-=p*log(p);}}
  ofstream o(path);o<<setprecision(14)<<"{\"phi\":";arr(o,best.phi);o<<",\"bank\":";arr(o,best.bank);o<<",\"histogram\":";arr(o,h);
  o<<",\"score\":"<<best.score<<",\"weighted_coverage\":"<<covered/n<<",\"weighted_ic\":"<<ic/(n*(n-1))<<",\"weighted_entropy\":"<<entropy<<",\"support\":"<<support<<",\"awake_seconds\":"<<awake()-begin<<",\"proposals\":"<<moves<<",\"accepts\":"<<accepts<<",\"replica_swaps\":"<<swaps<<",\"max_cache_error\":"<<err<<"}\n";};
 while(awake()-begin<seconds){
  for(int i=0;i<R;i++)for(int j=0;j<4;j++){moves++;accepts+=s[i].step(d,r,temp[i]);if(s[i].score>best.score)best=s[i];}
  if(++sweep%8==0)for(int i=sweep/8%2;i+1<R;i+=2){double v=(1./temp[i]-1./temp[i+1])*(s[i+1].score-s[i].score);if(v>=0||generate_canonical<double,53>(r)<exp(v)){swap(s[i],s[i+1]);swaps++;}}
  if(sweep%4096==0){for(auto&x:s){double old=x.score;x.rebuild(d);err=max(err,abs(old-x.score));if(err>1e-5||!x.legal(d))throw runtime_error("concentration audit");}s.back().init(d,r,mode);}
  if(awake()-last>=30){output(out+".checkpoint.json");cerr<<"A "<<awake()-begin<<" score="<<best.score<<" moves="<<moves<<"\n";last=awake();}
 }
 best.rebuild(d);if(!best.legal(d))throw runtime_error("final illegal");output(out);
}
struct Substitution {
 Data&d;vector<int>token,y,marked;array<vector<int>,83>at;array<int,83>mapping{};vector<double>term;double score=0;int generation=0;bool robust;
 Substitution(Data&dd,const array<int,83>&phi,const array<int,83>&bank,bool rb):d(dd),robust(rb){
  token.resize(d.c.size());y.resize(token.size());marked.assign(token.size(),0);term.resize(token.size());
  for(int i=0;i<(int)token.size();i++){int z=(phi[d.c[i]]+d.t[i])%83;token[i]=bank[z]?z:-1;if(token[i]>=0)at[z].push_back(i);}
 }
 double value(int i)const{
  if(y[i]<0)return -4.5;
  int h[3]={d.A-1,d.A-1,d.A-1};for(int j=1;j<=3;j++)if(i-j>=d.start[i])h[3-j]=y[i-j]<0?d.A-1:y[i-j];
  double v=d.lm[((h[0]*d.A+h[1])*d.A+h[2])*d.A+y[i]];return robust?max(-5.,v):v;
 }
 void init(const array<int,83>&bank,mt19937_64&r){vector<int>letters(d.A);iota(letters.begin(),letters.end(),0);shuffle(letters.begin(),letters.end(),r);mapping.fill(-1);int k=0;for(int z=0;z<83;z++)if(bank[z])mapping[z]=letters[k++];rebuild();}
 void rebuild(){score=0;for(int i=0;i<(int)y.size();i++)y[i]=token[i]<0?-1:mapping[token[i]];for(int i=0;i<(int)y.size();i++){term[i]=value(i);score+=term[i];}}
 bool step(mt19937_64&r,double temperature){int a,b;do{a=r()%83;}while(mapping[a]<0);do{b=r()%83;}while(a==b||mapping[b]<0);vector<int>affected;
  if(++generation>=2000000000){fill(marked.begin(),marked.end(),0);generation=1;}
  auto visit=[&](int z){for(int i:at[z])for(int j=i;j<min(d.end[i],i+4);j++)if(marked[j]!=generation){marked[j]=generation;affected.push_back(j);}};visit(a);visit(b);
  double before=0;for(int i:affected)before+=term[i];swap(mapping[a],mapping[b]);for(int i:at[a])y[i]=mapping[a];for(int i:at[b])y[i]=mapping[b];double after=0;for(int i:affected)after+=value(i);
  double delta=after-before;bool accept=delta>=0||generate_canonical<double,53>(r)<exp(delta/temperature);
  if(accept){score+=delta;for(int i:affected)term[i]=value(i);}else{swap(mapping[a],mapping[b]);for(int i:at[a])y[i]=mapping[a];for(int i:at[b])y[i]=mapping[b];}return accept;
 }
};
void substitution(Data&d,string table,string coords,double seconds,uint64_t seed,string out,bool robust){
 double begin=awake();ifstream f(table,ios::binary);d.lm.resize(d.A*d.A*d.A*d.A);f.read((char*)d.lm.data(),d.lm.size()*sizeof(float));if(!f)throw runtime_error("LM table");
 array<int,83>phi,bank;ifstream g(coords);for(int&x:phi)g>>x;for(int&x:bank)g>>x;if(!g||accumulate(bank.begin(),bank.end(),0)!=d.A)throw runtime_error("coords");
 mt19937_64 r(seed);Substitution s(d,phi,bank,robust);s.init(bank,r);array<int,83>best=s.mapping;double bestscore=s.score;uint64_t proposals=0,restarts=0;double err=0,last=begin;
 while(awake()-begin<seconds){
  s.init(bank,r);restarts++;
  for(int step=0;step<120000;step++){
   double temp=max(.08,10.*pow(1.-double(step)/120000,2));s.step(r,temp);proposals++;
   if(s.score>bestscore){bestscore=s.score;best=s.mapping;}
   if(step%8192==0&&awake()-begin>=seconds)break;
  }
  if(restarts%8==0){double old=s.score;s.rebuild();err=max(err,abs(s.score-old));if(err>1e-6)throw runtime_error("LM cache");}
  if(awake()-last>=30){cerr<<"B "<<awake()-begin<<" score="<<bestscore<<" restarts="<<restarts<<"\n";last=awake();}
 }
 s.mapping=best;s.rebuild();err=max(err,abs(s.score-bestscore));if(err>1e-6)throw runtime_error("final LM cache");
 vector<vector<int>>raw(9),projected(9);double fullscore=0;int missing=0;
 for(int i=0;i<(int)d.c.size();i++){
  int b=d.b[i],v=s.y[i];raw[b].push_back(v);int h[3]={d.A-1,d.A-1,d.A-1};for(int j=1;j<=3;j++)if((int)projected[b].size()>=j)h[3-j]=projected[b][projected[b].size()-j];int index=((h[0]*d.A+h[1])*d.A+h[2])*d.A;
  if(v<0){v=max_element(d.lm.begin()+index,d.lm.begin()+index+d.A)-(d.lm.begin()+index);missing++;}projected[b].push_back(v);fullscore+=d.lm[index+v];
 }
 ofstream o(out);o<<setprecision(14)<<"{\"mapping\":";arr(o,best);o<<",\"score\":"<<bestscore<<",\"projected_logp\":"<<fullscore<<",\"missing\":"<<missing<<",\"proposals\":"<<proposals<<",\"restarts\":"<<restarts<<",\"awake_seconds\":"<<awake()-begin<<",\"max_cache_error\":"<<err<<",\"raw\":[";
 for(int j=0;j<9;j++){if(j)o<<",";arr(o,raw[j]);}o<<"],\"projected\":[";for(int j=0;j<9;j++){if(j)o<<",";arr(o,projected[j]);}o<<"]}\n";
}
int main(int argc,char**argv){try{
 Wake wake;if(argc<2)throw runtime_error("mode");string mode=argv[1];
 if(mode=="A"){if(argc!=8)throw runtime_error("A packet alphabet seconds seed out robust");Data d(argv[2],stoi(argv[3]));concentration(d,stod(argv[4]),stoull(argv[5]),argv[6],stoi(argv[7]));}
 else if(mode=="B"){if(argc!=10)throw runtime_error("B packet alphabet table coords seconds seed out robust");Data d(argv[2],stoi(argv[3]));substitution(d,argv[4],argv[5],stod(argv[6]),stoull(argv[7]),argv[8],stoi(argv[9]));}
 else throw runtime_error("mode");return 0;
 }catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
