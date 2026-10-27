// Frozen exact Euler and spectrum implementation, extended output only.
#define main frozen_screen_main
#include "near_class_cycle_screen_20261026.cpp"
#undef main
int main(int argc,char**argv){try{
 if(argc!=6)throw runtime_error("packets output draws seed cap_seconds");Wake wake;double begin=awake();ifstream f(argv[1]);int P;f>>P;int B=stoi(argv[3]);double cap=stod(argv[5]);mt19937_64 rng(stoull(argv[4]));ofstream o(argv[2]);o<<setprecision(14)<<"trial,max_z,p_cycle,z83,p83,D,lag83,top_lag\n";
 for(int trial=0;trial<P;trial++){
  int n,m;f>>n>>m;vector<vector<int>>ct;vector<int>cut;vector<Euler>sam;
  for(int j=0;j<m;j++){int l,k;f>>l>>k;vector<int>x(l);for(int&v:x)f>>v;ct.push_back(x);cut.push_back(k);sam.emplace_back(vector<int>(x.begin()+k,x.end()),n);}if(!f)throw runtime_error("packet");
  auto scores=[&](const vector<vector<int>>&x){auto s=spectrum(x,cut,n);array<int,82>v;for(int L=2;L<=83;L++)v[L-2]=s.w[L]+s.c[L]+s.w[2*L]+s.c[2*L];return v;};
  vector<array<int,82>> sc{scores(ct)};for(int b=0;b<B;b++){auto x=ct;for(int j=0;j<m;j++){auto z=sam[j].draw(rng);copy(z.begin(),z.end(),x[j].begin()+cut[j]);}sc.push_back(scores(x));}
  array<double,82>mu{},sd{},z{};for(auto&v:sc)for(int j=0;j<82;j++)mu[j]+=v[j];for(double&x:mu)x/=sc.size();for(auto&v:sc)for(int j=0;j<82;j++)sd[j]+=pow(v[j]-mu[j],2);for(double&x:sd)x=sqrt(x/sc.size());vector<double>mx;int g83=0;
  for(auto&v:sc){double best=-1e100;for(int j=0;j<82;j++)best=max(best,sd[j]>0?(v[j]-mu[j])/sd[j]:0.);mx.push_back(best);}for(int j=0;j<82;j++)z[j]=sd[j]>0?(sc[0][j]-mu[j])/sd[j]:0.;int ge=0;for(int b=1;b<=B;b++){ge+=mx[b]>=mx[0]-1e-12;g83+=sc[b][81]>=sc[0][81];}
  array<long long,41>raw{},opp{};for(int a=0;a<m;a++)for(int b=0;b<a;b++)for(int t=cut[a];t<(int)ct[a].size();t++)for(int u=cut[b];u<(int)ct[b].size();u++){int d=abs(t-u);if(d<=40){opp[d]++;raw[d]+=ct[a][t]==ct[b][u];}}
  long long nr=accumulate(raw.begin()+2,raw.end(),0LL),no=accumulate(opp.begin()+2,opp.end(),0LL);double D=(double(raw[1])/opp[1])/(double(nr)/no);
  o<<trial<<","<<mx[0]<<","<<double(ge+1)/(B+1)<<","<<z[81]<<","<<double(g83+1)/(B+1)<<","<<D<<","<<sc[0][81]<<","<<(max_element(z.begin(),z.end())-z.begin()+2)<<"\n";o.flush();if(awake()-begin>cap)throw runtime_error("own batch awake cap");
 }
 return 0;
 }catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
