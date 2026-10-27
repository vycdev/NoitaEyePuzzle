// Exact finite-menu inverse stepping. Four independent single-thread shards.
#define NOMINMAX
#include <windows.h>
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>
using namespace std;
int mod(int x){x%=83;return x<0?x+83:x;}
double awake(){ULONGLONG t=0;if(!QueryUnbiasedInterruptTime(&t))throw runtime_error("clock");return t/1e7;}
struct Wake{Wake(){SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED);}~Wake(){SetThreadExecutionState(ES_CONTINUOUS);}};
int getint(istream& f){int32_t x;f.read(reinterpret_cast<char*>(&x),4);if(!f)throw runtime_error("binary input");return x;}
struct Row{
 int packet,deck,d,s,phase,a,b,cut_scale,m,frame,length;vector<int> tokens;
};
void write(ostream& f,const Row&r){
 f<<"{\"packet\":"<<r.packet<<",\"deck\":"<<r.deck<<",\"d\":"<<r.d<<",\"s\":"<<r.s
  <<",\"phase\":"<<r.phase<<",\"a\":"<<r.a<<",\"b\":"<<r.b<<",\"cut_scale\":"<<r.cut_scale<<",\"m\":"<<r.m
  <<",\"frame\":"<<r.frame<<",\"length\":"<<r.length<<",\"tokens\":[";
 for(size_t i=0;i<r.tokens.size();i++){if(i)f<<',';f<<r.tokens[i];}f<<"]}\n";
}
int decode(const array<int,83>&deck,const array<int,83>&basepos,const vector<int>&wire,
                   int di,int s,int phase,int a,int b,int cut_scale,int m,int frame,int*out){
 int start=frame==1?0:1,h=mod(phase-(frame==2?cut_scale*wire[0]:0));
 int j=mod((basepos[wire[start]]+h)*di);
 if(j>=m)return 0;
 int P[83],D[83];memcpy(P,basepos.data(),sizeof P);memcpy(D,deck.data(),sizeof D);
 int length=0;
 for(int t=start;t<(int)wire.size();t++){
  int c=wire[t],at=P[c];j=mod((at+h)*di);if(j>=m)break;
  out[length++]=j;h=mod(h+s);
  int target=mod(a*j+b-h),other=D[target];
  D[at]=other;D[target]=c;P[c]=target;P[other]=at;
 }
 return length;
}
int main(int argc,char**argv){
 try{
  if(argc==3&&string(argv[1])=="--audit"){
   Wake wake;ifstream f(argv[2],ios::binary);int cases=getint(f);uint64_t chars=0;
   for(int t=0;t<cases;t++){
    array<int,83>D,P;for(int i=0;i<83;i++){D[i]=getint(f);P[D[i]]=i;}
    int d=getint(f),s=getint(f),phase=getint(f),a=getint(f),b=getint(f),cut=getint(f),m=getint(f),frame=getint(f);
    int n=getint(f);vector<int>w(n),got(n);for(int&x:w)x=getint(f);
    int count=getint(f);vector<int>want(count);for(int&x:want)x=getint(f);
    int di=1;while(di*d%83!=1)di++;
    int len=decode(D,P,w,di,s,phase,a,b,cut,m,frame,got.data());
    if(len!=count||!equal(want.begin(),want.end(),got.begin()))throw runtime_error("native physical audit mismatch "+to_string(t));
    chars+=len;
   }
   cout<<"{\"status\":\"PASS\",\"cases\":"<<cases<<",\"decoded_characters\":"<<chars<<"}"<<endl;return 0;
  }
  if(argc!=7)throw runtime_error("menu input output awake_deadline long_threshold");
  Wake wake;double until=stod(argv[4]);int threshold=stoi(argv[5]);
  // argc includes one explicit version token to avoid silently accepting stale launchers.
  if(string(argv[6])!="v2")throw runtime_error("version");
  ifstream input(argv[2],ios::binary);int nd=getint(input),np=getint(input);
  vector<array<int,83>> decks(nd),pos(nd);
  for(int k=0;k<nd;k++)for(int i=0;i<83;i++){int c=getint(input);decks[k][i]=c;pos[k][c]=i;}
  vector<vector<int>> packets(np);
  for(auto&w:packets){int n=getint(input);w.resize(n);for(int&i:w)i=getint(input);}
  string prefix=argv[3];ofstream longs(prefix+"_long.jsonl"),topout(prefix+"_top.jsonl");
  if(!longs||!topout)throw runtime_error("output");
  vector<vector<Row>> tops(np*2*3);vector<uint64_t> complete(np,0);
  int maxlen=0;for(auto&w:packets)maxlen=max(maxlen,(int)w.size());
  vector<vector<uint64_t>> hist(np*2*3,vector<uint64_t>(maxlen+1,0));
  vector<int> tokens(maxlen);
  uint64_t geom=0,settings=0,trials=0,full=0,longcount=0,ndouble=0,restricted=0,groups=0;
  ifstream menu(argv[1],ios::binary);if(!menu)throw runtime_error("menu");
  while(menu.peek()!=EOF){
   int deck=getint(menu),d=getint(menu),s=getint(menu),n=getint(menu),di=1;
   while(d*di%83!=1)di++;
   int8_t flags[2][83*83];memset(flags,-1,sizeof flags);
   vector<unsigned char> vv(n*5);menu.read(reinterpret_cast<char*>(vv.data()),vv.size());if(!menu)throw runtime_error("menu rows");
   if(awake()>=until)throw runtime_error("awake time cap; retain UNKNOWN scope");
   for(int v=0;v<n;v++){
    int phase=vv[5*v],a=vv[5*v+1],b=vv[5*v+2],cut_scale=vv[5*v+3],mask=vv[5*v+4];geom++;
    for(int m:{27,30}){
     int li=m==30,ab=a*83+b;
     if(flags[li][ab]<0){
      bool no_double=true,legal_base=true,active=true;bool readbank[83]={};
      for(int j=0;j<m;j++)readbank[d*j%83]=true;
      for(int j=0;j<m;j++){
       int z=(a*j+b)%83,q=(d*j+s)%83;
       if(readbank[z])no_double=false;if(readbank[q])legal_base=false;if(z==q)active=false;
      }
      flags[li][ab]=(no_double?1:0)+(no_double&&legal_base&&active?2:0);
     }
     int nf=(mask&1)+((mask>>1)&1)+((mask>>2)&1);
     if(flags[li][ab]&1)ndouble+=nf;if(flags[li][ab]&2)restricted+=nf;
     for(int frame=0;frame<3;frame++){
      if(!(mask&(1<<frame)))continue;
      settings++;
      for(int p=0;p<np;p++){
       int len=decode(decks[deck],pos[deck],packets[p],di,s,phase,a,b,cut_scale,m,frame,tokens.data());
       trials++;hist[(p*2+li)*3+frame][len]++;
       int want=(int)packets[p].size()-(frame==1?0:1);bool isfull=len==want;
       if(isfull){full++;complete[p]++;}
       auto& tt=tops[(p*2+(m==30))*3+frame];
       bool keep=tt.size()<20||len>tt.back().length;
       if(len>=threshold||isfull||keep){
        Row r{p,deck,d,s,phase,a,b,cut_scale,m,frame,len,vector<int>(tokens.begin(),tokens.begin()+len)};
        if(len>=threshold||isfull){write(longs,r);longcount++;}
        if(keep){
         tt.push_back(std::move(r));stable_sort(tt.begin(),tt.end(),[](const Row&x,const Row&y){return x.length>y.length;});
         if(tt.size()>20)tt.pop_back();
        }
       }
      }
     }
    }
   }
   groups++;
   if(groups%100==0)cout<<"groups="<<groups<<" geometries="<<geom<<" trials="<<trials<<" complete="<<full<<endl;
  }
  for(const auto&tt:tops)for(const auto&r:tt)write(topout,r);
  ofstream summary(prefix+"_summary.json");
  summary<<"{\"status\":\"COMPLETE\",\"totals\":{\"geometry\":"<<geom<<",\"numeric_settings\":"<<settings
   <<",\"message_trials\":"<<trials<<",\"complete\":"<<full<<",\"long\":"<<longcount
   <<",\"universal_no_double_settings\":"<<ndouble<<",\"restricted_anchor_settings\":"<<restricted
   <<"},\"complete_by_packet\":[";
  for(int p=0;p<np;p++){if(p)summary<<',';summary<<complete[p];}summary<<"],\"histogram\":[";
  bool first=true;for(int p=0;p<np;p++)for(int li=0;li<2;li++)for(int f=0;f<3;f++)for(int l=0;l<=maxlen;l++){
   auto count=hist[(p*2+li)*3+f][l];if(!count)continue;
   if(!first)summary<<',';first=false;summary<<'['<<p<<','<<(li?30:27)<<','<<f<<','<<l<<','<<count<<']';
  }
  summary<<"]}\n";
  return 0;
 }catch(const exception&e){cerr<<e.what()<<endl;return 2;}
}
