// Exact reduced puzzle keysets vs independent literal rank-count enumeration.
#define CD1186_LIBRARY
#include "bm1203_solver.cpp"
#include <set>
array<int,4> literalScore(int name,int h,int x){
 if(name==0)return {((2*x+1)*(1+(13*h+29)%166))%167,x,0,0};
 if(name==1){int z=1;for(int i=0;i<(x+(7*h+3)%88)%88;i++)z=z*3%89;return {z,x,0,0};}
 int a=1,b=1;string binary;for(int n=x+1;n;n/=2)binary=char('0'+n%2)+binary;
 for(size_t i=1;i<binary.size();i++)if(binary[i]=='0')b+=a;else a+=b;
 return {(a+(1+(11*h+7)%96)*b)%97,b,a,x};
}
int literal(int name,int a,int prev,int t,int c,const vector<int>&tau){
 int h=(t+(t?tau[prev]:0))%13,x=(a+1+c)%83,rank=0;auto score=literalScore(name,h,x);
 for(int y=0;y<83;y++)if(literalScore(name,h,y)<score)rank++;
 return rank;
}
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);int name;in>>name;
 ofstream receipt(argv[2]);receipt<<"{\"status\":\"PASS\",\"cases\":[";mt19937 rng(1203107777);
 for(int z=0;z<12;z++){
  Memory en;en.A=2+z%2;en.r=3;en.name=name;en.init();en.periods={13};en.ks={0};en.us={1};en.es={1};en.cs={0,1};for(auto&o:en.offsets)o={0};en.enumerate=true;en.deadline=chrono::steady_clock::now()+chrono::seconds(30);
  vector<vector<int>>data(2,vector<int>(2)),crib(2,vector<int>(2,-1)),pt=data;vector<int>tau(27);for(int&a:tau)a=rng()%3;Key held;held.P=13;held.k=0;held.u=1;held.e=1;held.c=rng()%2;en.key=held;en.resetmaps();array<int,83>sig;iota(sig.begin(),sig.end(),0);shuffle(sig.begin(),sig.end(),rng);
  for(int b=0;b<2;b++)for(int t=0;t<2;t++){int a=rng()%en.A;pt[b][t]=a;data[b][t]=sig[literal(name,a,t?pt[b][t-1]:0,t,held.c,tau)];if(z%3==0&&t==0)crib[b][t]=a;}
  int best=0;Answer witness;array<int,27>wt;auto a=en.run(data,crib,false,best,witness,wt);if(a.status==2)return 10;set<string>got(en.solutionSet.begin(),en.solutionSet.end()),want;
  int tsmax=1,strings=1;for(int a=0;a<en.A;a++)tsmax*=3;for(int i=0;i<4;i++)strings*=en.A;
  for(int c:{0,1})for(int ts=0;ts<tsmax;ts++)for(int text=0;text<strings;text++){
   int v=text;vector<int>aa(4);for(int&x:aa){x=v%en.A;v/=en.A;}v=ts;vector<int>tt(27);for(int a=0;a<en.A;a++){tt[a]=v%3;v/=3;}array<int,83>q,owner;q.fill(-1);owner.fill(-1);bool ok=true;
   for(int b=0;b<2&&ok;b++)for(int t=0;t<2&&ok;t++){
    int letter=aa[b*2+t];if(crib[b][t]>=0&&crib[b][t]!=letter){ok=false;break;}int x=literal(name,letter,t?aa[b*2+t-1]:0,t,c,tt);int g=data[b][t];if((q[g]>=0&&q[g]!=x)||(owner[x]>=0&&owner[x]!=g)){ok=false;break;}q[g]=x;owner[x]=g;
   }
   if(ok){ostringstream ss;ss<<c<<'|';for(int a=0;a<en.A;a++)ss<<tt[a]<<',';ss<<'|';for(int a:aa)ss<<a;ss<<'|';for(int g=0;g<83;g++)if(q[g]>=0)ss<<g<<':'<<q[g]<<',';want.insert(ss.str());}
  }
  if(got!=want){cerr<<"mismatch "<<z<<" got "<<got.size()<<" want "<<want.size()<<endl;return 11;}
  if(z)receipt<<',';receipt<<"{\"case\":"<<z<<",\"complete_solutions\":"<<got.size()<<",\"enumerated_tuples\":"<<strings*2*tsmax<<",\"equal\":true}";
 }
 Memory en;en.name=name;en.r=3;en.A=2;en.init();en.periods={13};en.ks={0};en.us={1};en.es={1};en.cs={0};for(auto&o:en.offsets)o={0};en.supplied=true;en.held.P=13;en.held.k=0;en.held.u=1;en.held.e=1;en.held.c=0;en.held.o.fill(0);en.tauGiven=true;en.heldtau.fill(0);en.deadline=chrono::steady_clock::now()+chrono::seconds(5);
 vector<int>tt(27);int x=literal(name,0,0,0,0,tt),y=literal(name,1,0,0,0,tt);if(x==y)return 12;
 int best=0;Answer witness;array<int,27>wt;auto fault=en.run({{7},{7}},{{0},{1}},false,best,witness,wt);if(fault.status!=0)return 13;
 receipt<<"],\"proved_UNSAT_fault\":{\"status\":\"UNSAT\",\"same_BOS_glyph_different_letters\":true,\"distinct_rank_sites\":["<<x<<','<<y<<"],\"arbitrary_common_bijection\":true}}\n";
}
