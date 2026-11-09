// Independent finite puzzle oracle: every paid reduced tuple and text.
#define M106_LIBRARY
#include "cs1213_solver.cpp"
#include <set>
#include <map>
int literalRank(int a,int c,int t,int b,int v,const Clock&en){
 int coord=t<49?t:t-en.align[b];int delta=en.law==1?0:en.law==2?7:en.law==3?v:en.law==4?6-v:en.law==5?13%7:en.law==6?7*(v%2):en.law==7?v*(v+1)/2:v*v%17;int w=(v+(t>=49&&t>=en.align[b]+delta))%7;int j=mod(coord+en.steps[w],13);int x=(a+1+c+7*j+5)%83;pair<int,int> target{__builtin_popcount((unsigned)x)%(1+j%6),x};int z=0;
 for(int y=0;y<83;y++)if(pair<int,int>{__builtin_popcount((unsigned)y)%(1+j%6),y}<target)z++;
 if(t>=49&&b){int e=2*b+1;while(gcd(e,82)!=1)e++;z=(power((z+3*b)%83,e,83)+b*b)%83;}return z;
}
int main(int argc,char**argv){
 ifstream in(argv[1]);Clock proto;if(!readclock(in,proto))return 2;int fixed;in>>fixed;vector<int>given=readvec(in);in>>proto.law;if(!in)return 3;ofstream receipt(argv[2]);receipt<<"{\"status\":\"PASS\",\"cases\":[";mt19937 rng(1213300077);
 for(int z=0;z<12;z++){
  Clock en;en.law=proto.law;en.S=proto.S;en.C=proto.C;en.r=fixed?proto.r:2;en.steps=proto.steps;en.reset=proto.reset;en.context=proto.context;en.early=proto.early;en.late=proto.late;en.resets=proto.resets;en.copyReset=proto.copyReset;en.initial=proto.initial;en.A=2+(z%2);en.init();en.periods={13};en.ks={0};en.us={1};en.es={1};en.cs={0,1};for(auto&o:en.offsets)o={0};en.enumerate=true;en.tauGiven=fixed;en.heldtau=given;en.deadline=chrono::steady_clock::now()+chrono::seconds(60);
  int n=z<6?2:130;vector<vector<int>>pt(2,vector<int>(n)),data=pt,crib=pt;vector<int>tau(en.C);for(int&v:tau)v=rng()%en.r;if(fixed)tau=given;int pc=rng()%2;array<int,83>sig;iota(sig.begin(),sig.end(),0);shuffle(sig.begin(),sig.end(),rng);if(n>2)en.sigma=vector<int>(sig.begin(),sig.end());
  for(int b=0;b<2;b++){int s=en.initial;for(int t=0;t<n;t++){if(find(en.resets.begin(),en.resets.end(),t)!=en.resets.end()||(en.copyReset&&t==en.align[b]))s=en.reset[s];int a=rng()%en.A;pt[b][t]=a;crib[b][t]=(n>2&&t<n-2)?a:-1;data[b][t]=sig[literalRank(a,pc,t,b,t?tau[en.context[s]]:0,en)];s=(t<24?en.early:en.late)[s][a];}}
  int best=0;Answer witness;vector<int>wt;auto a=en.run(data,crib,false,best,witness,wt);if(a.status==2)return 10;set<string>got(en.solutionSet.begin(),en.solutionSet.end()),want;map<string,int>classes;
  int tsmax=1;if(!fixed)for(int c=0;c<en.C;c++)tsmax*=en.r;int texts=1;for(int i=0;i<4;i++)texts*=en.A;
  for(int c:{0,1})for(int ti=0;ti<tsmax;ti++)for(int pi=0;pi<texts;pi++){
   vector<int>tt=fixed?given:vector<int>(en.C);int v=ti;if(!fixed)for(int&q:tt){q=v%en.r;v/=en.r;}v=pi;auto pp=pt;for(int b=0;b<2;b++)for(int t=n-2;t<n;t++){pp[b][t]=v%en.A;v/=en.A;}
   array<int,83>q,own;q.fill(-1);own.fill(-1);if(n>2)for(int x=0;x<83;x++){q[sig[x]]=x;own[x]=sig[x];}bool ok=true;
   for(int b=0;b<2&&ok;b++){int state=en.initial;for(int t=0;t<n&&ok;t++){
    if(find(en.resets.begin(),en.resets.end(),t)!=en.resets.end()||(en.copyReset&&t==en.align[b]))state=en.reset[state];int letter=pp[b][t],x=literalRank(letter,c,t,b,t?tt[en.context[state]]:0,en),g=data[b][t];
    if((q[g]>=0&&q[g]!=x)||(own[x]>=0&&own[x]!=g)){ok=false;break;}q[g]=x;own[x]=g;state=(t<24?en.early:en.late)[state][letter];
   }}
   if(ok){ostringstream ss;ss<<c<<'|';for(int x:tt)ss<<x<<',';ss<<'|';for(auto&r:pp)for(int x:r)ss<<x;ss<<'|';array<bool,83>seen{};for(auto&r:data)for(int g:r)seen[g]=true;for(int g=0;g<83;g++)if(seen[g])ss<<g<<':'<<q[g]<<',';want.insert(ss.str());classes[ss.str()]=pp==pt?0:1;}
  }
  if(got!=want){cerr<<"mismatch "<<z<<" got "<<got.size()<<" want "<<want.size()<<endl;return 11;}
  long identity=0,other=0;for(auto&[s,k]:classes)(k?other:identity)++;
  if(z)receipt<<',';receipt<<"{\"case\":"<<z<<",\"cells\":"<<2*n<<",\"cross49\":"<<(n>49?"true":"false")<<",\"complete_keys\":"<<got.size()<<",\"enumerated_tuples\":"<<texts*2*tsmax<<",\"identity_text_keys\":"<<identity<<",\"other_finite_trace_keys\":"<<other<<",\"equal\":true}";
 }
 Dom bad;for(int g=0;g<83;g++)bad[g]=Bits(1)<<g;bad[1]=1;array<int,83>qq;if(proto.match(bad,qq))return 12;
 receipt<<"],\"injectivity_mutant_caught\":true,\"oracle_literal_rank\":true,\"all_finite_keys_classified\":true,\"unused_naming_completions_quotiented\":true}\n";
}
