// Ciphertext-only pure progressive approximation. Never discovers input files.
#define main frozen_screen_main
#include "near_class_cycle_screen_20261026.cpp"
#undef main
#include <cstdint>

struct Event {int label,t,body,prev,end;double weight;};
struct Model {
 int A;vector<Event> ev;vector<vector<int>>bylabel;vector<float>lm;
 Model(const string&packet,const string&table,int aa):A(aa),bylabel(83){
  ifstream f(packet);int n,m;f>>n>>m;if(n!=83||m!=9)throw runtime_error("packet");
  for(int j=0;j<m;j++){
   int size,k;f>>size>>k;int start=ev.size();
   for(int t=0;t<size;t++){
    int c;f>>c;if(c<0||c>=83)throw runtime_error("label");
    int id=ev.size();ev.push_back({c,t,j,start,start+size,1.+2.*exp(-t/30.)});bylabel[c].push_back(id);
   }
  }
  if(!f)throw runtime_error("packet parse");
  ifstream g(table,ios::binary);lm.resize(A*A*A*A);g.read((char*)lm.data(),lm.size()*sizeof(float));
  if(!g)throw runtime_error("language table");
 }
};
struct State {
 array<int,83>phi{},lambda{};
 vector<int>coord,y,slot,mark;vector<double>terms;
 array<vector<int>,83>at;
 double score=0;int generation=0;
 void initialize(Model&m,mt19937_64&r){
  iota(phi.begin(),phi.end(),0);shuffle(phi.begin()+1,phi.end(),r);
  vector<int>rs(83);iota(rs.begin(),rs.end(),0);bool ok=false;
  for(int trial=0;trial<10000&&!ok;trial++){
   shuffle(rs.begin(),rs.end(),r);lambda.fill(-1);int used=0;
   for(int z:rs)if(lambda[(z+82)%83]<0&&lambda[(z+1)%83]<0){lambda[z]=used++;if(used==m.A)break;}
   ok=used==m.A;
  }
  if(!ok)throw runtime_error("read independent set");
  vector<int>letters(m.A);iota(letters.begin(),letters.end(),0);shuffle(letters.begin(),letters.end(),r);
  for(int&v:lambda)if(v>=0)v=letters[v];rebuild(m);
 }
 void rebuild(Model&m){
  int count=m.ev.size();coord.resize(count);y.resize(count);slot.resize(count);terms.resize(count);mark.assign(count,0);generation=0;
  for(auto&v:at)v.clear();
  for(int i=0;i<count;i++){
   int z=(phi[m.ev[i].label]+m.ev[i].t)%83;coord[i]=z;y[i]=lambda[z];slot[i]=at[z].size();at[z].push_back(i);
  }
  score=0;for(int i=0;i<count;i++){terms[i]=term(m,i);score+=terms[i];}
 }
 double term(Model&m,int i)const{
  // Missing read = fixed penalty. Unknown contexts are masked as spaces.
  if(y[i]<0)return -4.5*m.ev[i].weight;
  int h[3]={m.A-1,m.A-1,m.A-1};
  for(int j=1;j<=3;j++)if(i-j>=m.ev[i].prev)h[3-j]=y[i-j]<0?m.A-1:y[i-j];
  double v=m.lm[((h[0]*m.A+h[1])*m.A+h[2])*m.A+y[i]];
  return max(-5.,v)*m.ev[i].weight;
 }
 void move_coord(int id,int z){
  int old=coord[id],last=at[old].back();at[old][slot[id]]=last;slot[last]=slot[id];at[old].pop_back();
  coord[id]=z;slot[id]=at[z].size();at[z].push_back(id);
 }
 bool legal(Model&m)const{
  set<int>pp(phi.begin(),phi.end()),ll;int used=0;
  for(int z=0;z<83;z++)if(lambda[z]>=0){used++;ll.insert(lambda[z]);if(lambda[(z+1)%83]>=0)return false;}
  return phi[0]==0&&pp.size()==83&&*pp.begin()==0&&*pp.rbegin()==82&&used==m.A&&(int)ll.size()==m.A&&*ll.begin()==0&&*ll.rbegin()==m.A-1;
 }
 bool proposal(Model&m,mt19937_64&r,double temperature){
  auto integer=[&](int n){return int(r()%n);};
  int type=integer(100),a,b;vector<int>changed;
  if(type<65){
   a=1+integer(82);do{b=1+integer(82);}while(b==a);
   changed=m.bylabel[a];changed.insert(changed.end(),m.bylabel[b].begin(),m.bylabel[b].end());
  }else{
   do{a=integer(83);}while(lambda[a]<0);
   if(type<82){do{b=integer(83);}while(b==a||lambda[b]<0);}
   else{
    b=integer(83);if(lambda[b]>=0)return false;
    auto occupied=[&](int z){return z!=a&&lambda[z]>=0;};
    if(occupied((b+1)%83)||occupied((b+82)%83))return false;
   }
   changed=at[a];changed.insert(changed.end(),at[b].begin(),at[b].end());
  }
  generation++;if(generation==2000000000){fill(mark.begin(),mark.end(),0);generation=1;}
  vector<int>affected,oldcoord,oldy;oldcoord.reserve(changed.size());oldy.reserve(changed.size());
  for(int i:changed){
   oldcoord.push_back(coord[i]);oldy.push_back(y[i]);
   for(int j=i;j<min(m.ev[i].end,i+4);j++)if(mark[j]!=generation){mark[j]=generation;affected.push_back(j);}
  }
  double before=0;for(int i:affected)before+=terms[i];
  if(type<65){swap(phi[a],phi[b]);for(int i:changed){move_coord(i,(phi[m.ev[i].label]+m.ev[i].t)%83);y[i]=lambda[coord[i]];}}
  else{swap(lambda[a],lambda[b]);for(int i:changed)y[i]=lambda[coord[i]];}
  double after=0;for(int i:affected)after+=term(m,i);double delta=after-before;
  bool accept=delta>=0||generate_canonical<double,53>(r)<exp(delta/temperature);
  if(accept){score+=delta;for(int i:affected)terms[i]=term(m,i);}
  else{
   if(type<65)swap(phi[a],phi[b]);else swap(lambda[a],lambda[b]);
   for(int j=0;j<(int)changed.size();j++){int i=changed[j];if(type<65)move_coord(i,oldcoord[j]);y[i]=oldy[j];}
  }
  return accept;
 }
};
void json_output(const string&out,Model&m,State&s,double elapsed,uint64_t proposals,uint64_t accepts,uint64_t swaps,double error){
 if(!s.legal(m))throw runtime_error("illegal selected state");
 vector<vector<int>>raw(9),projected(9);double lm_score=0;int missing=0,capped=0;
 for(int i=0;i<(int)m.ev.size();i++){
  int b=m.ev[i].body;int y=s.y[i];raw[b].push_back(y);
  int h[3]={m.A-1,m.A-1,m.A-1};for(int j=1;j<=3;j++)if((int)projected[b].size()>=j)h[3-j]=projected[b][projected[b].size()-j];
  int index=((h[0]*m.A+h[1])*m.A+h[2])*m.A;
  if(y<0){y=max_element(m.lm.begin()+index,m.lm.begin()+index+m.A)-(m.lm.begin()+index);missing++;}
  projected[b].push_back(y);lm_score+=m.lm[index+y];capped+=s.y[i]>=0&&s.term(m,i)<=-5.*m.ev[i].weight+1e-10;
 }
 ofstream o(out);o<<setprecision(14)<<"{\"score\":"<<s.score<<",\"awake_seconds\":"<<elapsed<<",\"proposals\":"<<proposals<<",\"accepts\":"<<accepts<<",\"replica_swaps\":"<<swaps<<",\"incremental_max_error\":"<<error<<",\"missing_positions\":"<<missing<<",\"capped_positions\":"<<capped<<",\"projected_language_score\":"<<lm_score<<",\"phi\":";arr(o,s.phi);o<<",\"lambda\":";arr(o,s.lambda);
 o<<",\"raw\":[";for(int j=0;j<9;j++){if(j)o<<",";arr(o,raw[j]);}o<<"],\"projected\":[";for(int j=0;j<9;j++){if(j)o<<",";arr(o,projected[j]);}o<<"]}\n";
}
int main(int argc,char**argv){try{
 if(argc!=8&&argc!=9)throw runtime_error("packet table alphabet seconds seed output checkpoint [supplied]");
 Wake wake;double begin=awake();Model m(argv[1],argv[2],stoi(argv[3]));double seconds=stod(argv[4]);mt19937_64 rng(stoull(argv[5]));
 const int replicas=16;vector<State>chain(replicas);array<double,replicas>temp{};
 for(int i=0;i<replicas;i++){temp[i]=.4*pow(80.,double(i)/(replicas-1));chain[i].initialize(m,rng);}
 if(argc==9){
  ifstream f(argv[8]);for(int&x:chain[0].phi)f>>x;for(int&x:chain[0].lambda)f>>x;if(!f)throw runtime_error("supplied state");chain[0].rebuild(m);
 }
 State best=chain[0];if(argc!=9||seconds>0)for(auto&s:chain)if(s.score>best.score)best=s;
 uint64_t proposals=0,accepts=0,swaps=0,sweep=0;double last=begin,maxerror=0;
 while(awake()-begin<seconds){
  for(int i=0;i<replicas;i++)for(int k=0;k<4;k++){
   proposals++;accepts+=chain[i].proposal(m,rng,temp[i]);if(chain[i].score>best.score)best=chain[i];
  }
  if(++sweep%8==0)for(int i=sweep/8%2;i+1<replicas;i+=2){
   double delta=(1./temp[i]-1./temp[i+1])*(chain[i+1].score-chain[i].score);
   if(delta>=0||generate_canonical<double,53>(rng)<exp(delta)){swap(chain[i],chain[i+1]);swaps++;}
  }
  if(sweep%4096==0){
   for(auto&s:chain){double expected=0;for(int i=0;i<(int)m.ev.size();i++)expected+=s.term(m,i);maxerror=max(maxerror,abs(s.score-expected));if(abs(s.score-expected)>1e-6||!s.legal(m))throw runtime_error("cache or legality");s.score=expected;}
   chain.back().initialize(m,rng);
  }
  if(awake()-last>=30.){
   json_output(argv[7],m,best,awake()-begin,proposals,accepts,swaps,maxerror);
   cerr<<"elapsed="<<awake()-begin<<" best="<<best.score<<" proposals="<<proposals<<"\n";last=awake();
  }
 }
 double expected=0;for(int i=0;i<(int)m.ev.size();i++)expected+=best.term(m,i);maxerror=max(maxerror,abs(best.score-expected));
 if(maxerror>1e-6)throw runtime_error("final cache");best.score=expected;
 json_output(argv[6],m,best,awake()-begin,proposals,accepts,swaps,maxerror);return 0;
 }catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
