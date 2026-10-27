// Global replay for every repeated occurrence of every proposed letter action.
#define main frozen_screen_main
#include "near_class_cycle_screen_20261026.cpp"
#undef main

struct Data {
 int A;vector<int>c,t,b;vector<float>lm;
 Data(string path,int a):A(a){ifstream f(path);int n,m;f>>n>>m;if(n!=83||m!=9)throw runtime_error("packet");
  for(int j=0;j<m;j++){int size,k;f>>size>>k;for(int z=0;z<size;z++){int v;f>>v;if(v<0||v>=83)throw runtime_error("label");c.push_back(v);t.push_back(z);b.push_back(j);}}
  if(!f)throw runtime_error("parse");}
};

struct RepairState {
 array<int,83>phi{},lambda{};array<int,30>x{},y{};double score=-1e100;int missing=0;
 bool legal(int a)const{
  set<int>p(phi.begin(),phi.end()),letters;int count=0;
  for(int z=0;z<83;z++)if(lambda[z]>=0){if(lambda[(z+1)%83]>=0)return false;letters.insert(lambda[z]);count++;}
  if(p.size()!=83||phi[0]!=0||count!=a||(int)letters.size()!=a)return false;
  for(int b=0;b<a;b++){
   if(!((x[b]==-1&&y[b]==-1)||(0<=x[b]&&x[b]<y[b]&&y[b]<83)))return false;
   int r=find(lambda.begin(),lambda.end(),b)-lambda.begin(),z=(r+1)%83;
   if(x[b]>=0)z=z==x[b]?y[b]:z==y[b]?x[b]:z;
   if(lambda[z]>=0)return false;
  }return true;
 }
 double evaluate(Data&d,vector<vector<int>>*texts=nullptr){
  score=0;missing=0;array<int,83>deck,inv;array<int,3>h;int lastbody=-1;
  if(texts)texts->assign(9,{});
  for(int i=0;i<(int)d.c.size();i++){
   if(d.b[i]!=lastbody){iota(deck.begin(),deck.end(),0);iota(inv.begin(),inv.end(),0);h.fill(d.A-1);lastbody=d.b[i];}
   int pos=(inv[phi[d.c[i]]]+d.t[i])%83,b=lambda[pos],index=((h[0]*d.A+h[1])*d.A+h[2])*d.A;
   if(b<0){b=max_element(d.lm.begin()+index,d.lm.begin()+index+d.A)-(d.lm.begin()+index);missing++;score-=8.;}
   score+=max(-5.,double(d.lm[index+b]));h={h[1],h[2],b};if(texts)(*texts)[d.b[i]].push_back(b);
   if(x[b]>=0){int xx=(x[b]+249-(d.t[i]+1))%83,yy=(y[b]+249-(d.t[i]+1))%83;int ca=deck[xx],cb=deck[yy];swap(deck[xx],deck[yy]);inv[ca]=yy;inv[cb]=xx;}
  }return score;
 }
 void normalize(){int delta=phi[0];if(!delta)return;for(int&z:phi)z=(z+83-delta)%83;array<int,83>old=lambda;for(int z=0;z<83;z++)lambda[(z+83-delta)%83]=old[z];for(int b=0;b<30;b++)if(x[b]>=0){x[b]=(x[b]+83-delta)%83;y[b]=(y[b]+83-delta)%83;if(x[b]>y[b])swap(x[b],y[b]);}}
 void proposal(mt19937_64&r,int a){
  auto pick=[&](int n){return int(r()%n);};int type=pick(100);
  if(type<65){int b=pick(a),sub=pick(10);
   if(sub==0){x[b]=y[b]=-1;}else{int u,v;if(sub<6&&x[b]>=0){u=sub%2?x[b]:y[b];v=pick(83);}else{u=pick(83);v=pick(83);}if(u==v){x[b]=y[b]=-1;}else{x[b]=min(u,v);y[b]=max(u,v);}}
  }else if(type<80){int u,v;do{u=pick(83);}while(lambda[u]<0);do{v=pick(83);}while(lambda[v]<0||u==v);swap(lambda[u],lambda[v]);}
  else if(type<95){int u=pick(83),v=pick(83);if(u==v)return;swap(phi[u],phi[v]);normalize();}
  else{int u,v;do{u=pick(83);}while(lambda[u]<0);v=pick(83);if(lambda[v]>=0)return;swap(lambda[u],lambda[v]);}
 }
};
int main(int argc,char**argv){try{
 if(argc!=9)throw runtime_error("packet alphabet table initial seconds seed output supplied_swaps_or_dash");Wake wake;double begin=awake();Data d(argv[1],stoi(argv[2]));
 ifstream f(argv[3],ios::binary);d.lm.resize(d.A*d.A*d.A*d.A);f.read((char*)d.lm.data(),d.lm.size()*sizeof(float));if(!f)throw runtime_error("table");
 RepairState initial;initial.x.fill(-1);initial.y.fill(-1);ifstream g(argv[4]);for(int&z:initial.phi)g>>z;for(int&z:initial.lambda)g>>z;if(!g)throw runtime_error("initial");
 if(string(argv[8])!="-"){ifstream h(argv[8]);for(int b=0;b<d.A;b++)h>>initial.x[b]>>initial.y[b];if(!h)throw runtime_error("supplied swaps");}
 if(!initial.legal(d.A))throw runtime_error("illegal initial");initial.evaluate(d);
 double seconds=stod(argv[5]);mt19937_64 r(stoull(argv[6]));constexpr int R=16;vector<RepairState>s(R,initial);array<double,R>temp;for(int i=0;i<R;i++)temp[i]=.5*pow(100.,double(i)/(R-1));
 RepairState best=initial;uint64_t proposals=0,accepts=0,exchanges=0,sweep=0;double last=begin;
 auto output=[&](string path){vector<vector<int>>texts;double expected=best.score;best.evaluate(d,&texts);if(abs(expected-best.score)>1e-7)throw runtime_error("repair score");ofstream o(path);o<<setprecision(14)<<"{\"phi\":";arr(o,best.phi);o<<",\"lambda\":";arr(o,best.lambda);o<<",\"transpositions\":[";for(int b=0;b<d.A;b++)o<<(b?",":"")<<"["<<best.x[b]<<","<<best.y[b]<<"]";o<<"],\"plaintext\":[";for(int b=0;b<9;b++){if(b)o<<",";arr(o,texts[b]);}o<<"],\"score\":"<<best.score<<",\"missing\":"<<best.missing<<",\"initial_score\":"<<initial.score<<",\"initial_missing\":"<<initial.missing<<",\"proposals\":"<<proposals<<",\"accepts\":"<<accepts<<",\"exchanges\":"<<exchanges<<",\"awake_seconds\":"<<awake()-begin<<"}\n";};
 while(awake()-begin<seconds){
  for(int i=0;i<R;i++)for(int k=0;k<2;k++){
   proposals++;RepairState candidate=s[i];candidate.proposal(r,d.A);if(!candidate.legal(d.A))continue;candidate.evaluate(d);double delta=candidate.score-s[i].score;
   if(delta>=0||generate_canonical<double,53>(r)<exp(delta/temp[i])){s[i]=candidate;accepts++;if(candidate.score>best.score)best=candidate;}
  }
  if(++sweep%8==0)for(int i=sweep/8%2;i+1<R;i+=2){double v=(1./temp[i]-1./temp[i+1])*(s[i+1].score-s[i].score);if(v>=0||generate_canonical<double,53>(r)<exp(v)){swap(s[i],s[i+1]);exchanges++;}}
  if(sweep%4096==0)s.back()=initial;
  if(awake()-last>=30){output(string(argv[7])+".checkpoint.json");cerr<<"repair "<<awake()-begin<<" score="<<best.score<<" missing="<<best.missing<<"\n";last=awake();}
 }
 output(argv[7]);return 0;
 }catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
