// Root-only CARRY puzzle legality: no chronological search or letter recovery.
#define CD1186_LIBRARY
#include "sk1205_host.cpp"
struct Root:Memory {
 int mode=0;long hall=0,hallfail=0,unaryfail=0,offsetnodes=0,rootleaves=0;int deepest=0,maxcells=0;long trials=0;
 // Modes:0 full;1 first49;2 post49;3 free chart;4 free prephase;
 // 5 free postphase;6 Hall;7 per-body names;8 A83;9 free AF image;
 // 10 all offsets;11 all detents;12 free occurrence names;13 free BOS;
 vector<array<Bits,128>> lut,clut;array<unsigned,12> chunks{};
 array<Bits,24> qm{};array<bool,24> qs{};array<array<Bits,24>,9> pm{};array<array<bool,24>,9> ps{};
 struct Req {int g,t;};array<vector<Req>,9> preReq,postReq;
 void prepare(){
  init();lut.resize(400*12);clut.resize(9*12);
  for(int h=0;h<400;h++)for(int ch=0;ch<12;ch++)for(int v=1;v<128;v++){
   int x=ch*7+__builtin_ctz((unsigned)v);lut[h*12+ch][v]=lut[h*12+ch][v&(v-1)]|(x<83?Bits(1)<<ranks[h][x]:0);
  }
  for(int b=0;b<9;b++)for(int ch=0;ch<12;ch++)for(int v=1;v<128;v++){
   int x=ch*7+__builtin_ctz((unsigned)v);clut[b*12+ch][v]=clut[b*12+ch][v&(v-1)]|(x<83?Bits(1)<<charts[b][x]:0);
  }
 }
 void resetroot(){
  resetmaps();Bits site=0;for(int a=0;a<A;a++)site|=Bits(1)<<sites[a];if(mode==8||mode==9)site=ALL83;
  for(int ch=0;ch<12;ch++)chunks[ch]=(unsigned)(site>>(7*ch))&127;qs.fill(false);for(auto&v:ps)v.fill(false);
 }
 Bits mask(int b,bool post,int j){
  if(!qs[j]){Bits m=0;for(int ch=0;ch<12;ch++)m|=lut[(j+key.P*key.k)*12+ch][chunks[ch]];qm[j]=m;qs[j]=true;}
  if(!post)return qm[j];if(mode==3)return ALL83;
  if(!ps[b][j]){Bits m=0;for(int ch=0;ch<12;ch++)m|=clut[b*12+ch][(unsigned)(qm[j]>>(7*ch))&127];pm[b][j]=m;ps[b][j]=true;}return pm[b][j];
 }
 Bits allow(int b,int t){
  bool post=t>=49;if((mode==1&&!post)||(mode==2&&post)||mode==12)return ALL83;
  int j=mod(post?t-align[b]+key.o[b]:t,key.P);Bits m=0;
  bool freephase=(mode==11&&(t||(carry&&b)))||(mode==4&&!post)||(mode==5&&post);
  if(freephase){for(int q=0;q<key.P;q++)m|=mask(b,post,q);return m;}
  bool hp=t||(carry&&b);int vs=hp||mode==13?r:1;
  for(int v=0;v<vs;v++)m|=mask(b,post,(j+v)%key.P);return m;
 }
 bool apply(Dom&d,int b,int lo,int hi,int&count){
  for(int t=lo;t<hi;t++){d[ct[b][t]]&=allow(b,t);if(!d[ct[b][t]]){unaryfail++;return false;}maxcells=max(maxcells,++count);}return true;
 }
 bool hm(const Dom&d){if(mode==6)return true;array<int,83> q;hall++;bool ok=Engine::match(d,q);hallfail+=!ok;return ok;}
 bool visit(int b,Dom d,int count){
  offsetnodes++;if((offsetnodes&127)==0)check();deepest=max(deepest,b);
  if(b==(int)ct.size()){rootleaves++;return true;}
  if(ct[b].size()<=49||(mode!=10&&offsets[b].size()==1))return visit(b+1,d,count);
  vector<int> os;if(mode==10){os.resize(key.P);iota(os.begin(),os.end(),0);}else os=offsets[b];
  if(supplied&&mode!=10)os={held.o[b]};
  for(int o:os){key.o[b]=o;Dom dd=d;int n=count;if(apply(dd,b,49,ct[b].size(),n)&&hm(dd)&&visit(b+1,dd,n))return true;}return false;
 }
 bool filter(){
  if(mode==7){ // Forget only cross-body equality of the naming; each remains bijective.
   for(int b=0;b<(int)ct.size();b++){
    bool ok=false;vector<int> os=supplied?vector<int>{held.o[b]}:offsets[b];
    for(int o:os){key.o[b]=o;Dom d;d.fill(ALL83);int count=0;if(apply(d,b,0,ct[b].size(),count)&&hm(d)){ok=true;break;}}
    if(!ok)return false;deepest=max(deepest,b+1);
   }rootleaves++;return true;
  }
  Dom d;d.fill(ALL83);if(!sigma.empty())for(int x=0;x<83;x++)d[sigma[x]]=Bits(1)<<x;int count=0;
  for(int b=0;b<(int)ct.size();b++){
   if(!apply(d,b,0,min(49,(int)ct[b].size()),count))return false;
   if((mode!=10&&offsets[b].size()==1)||supplied){key.o[b]=supplied?held.o[b]:offsets[b][0];if(!apply(d,b,49,ct[b].size(),count))return false;}
  }
  if(!hm(d))return false;return visit(0,d,count);
 }
 void solve(ostream&out){
  auto start=chrono::steady_clock::now();bool pass=false,capped=false;
  try{for(int P:(supplied?vector<int>{held.P}:periods))for(int k:(supplied?vector<int>{held.k}:ks))for(int u:(supplied?vector<int>{held.u}:us))for(int e:(supplied?vector<int>{held.e}:es))for(int c:(supplied?vector<int>{held.c}:cs)){
   ++trials;if((trials&127)==0)check();key=Key{};key.P=P;key.k=k;key.u=u;key.e=e;key.c=c;resetroot();if(filter()){pass=true;goto done;}
  }}catch(runtime_error&){capped=true;}
  done:out.precision(15);out<<"{\"status\":\""<<(pass?"SURVIVES":capped?"CAPPED":"REJECTS_ALL")<<"\",\"mode\":"<<mode<<",\"trials\":"<<trials<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"hall_calls\":"<<hall<<",\"hall_fail\":"<<hallfail<<",\"unary_fail\":"<<unaryfail<<",\"offset_nodes\":"<<offsetnodes<<",\"deepest_offset_body\":"<<deepest<<",\"max_unary_cells_applied\":"<<maxcells<<",\"root_leaves\":"<<rootleaves<<",\"chronological_branches\":0";
  if(pass){out<<",\"outer_witness\":["<<key.P<<','<<key.k<<','<<key.u<<','<<key.e<<','<<key.c<<"],\"offset_witness\":";arrayjson(out,key.o);}out<<"}\n";
 }
};

#ifndef RC_ROOT_LIBRARY
int main(int argc,char**argv){if(argc!=4)return 2;ifstream in(argv[1]);Root en;double seconds;int fd;in>>seconds>>fd>>en.r>>en.A>>en.carry;en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto&o:en.offsets)o=readvec(in);en.ct=readrows(in);en.crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int&o:en.held.o)in>>o;}in>>en.tauGiven;if(en.tauGiven)for(int&a:en.heldtau)in>>a;if(!in)return 3;en.mode=atoi(argv[3]);en.prepare();en.deadline=chrono::steady_clock::now()+chrono::milliseconds((long)(seconds*1000));ofstream out(argv[2]);en.solve(out);}

#endif
