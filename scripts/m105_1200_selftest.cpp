// Independent complete enumeration for reduced memory-clock puzzle controls.
#define CD1186_LIBRARY
#include "m105_1200_solver.cpp"
#include <set>
int literal(int a,int prev,int t,int c,const vector<int>&tau,const vector<int>&gg,const vector<int>&steps,int reset,bool edge){
 bool active=t && (!reset || t%reset) && !(edge && t==49);
 int j=(t+(active?steps[tau[gg[prev]]]:0))%13;
 int z=(a+1+c+7*j+5)%83;pair<int,int> target{__builtin_popcount((unsigned)z)%(1+j%6),z};int rank=0;
 for(int y=0;y<83;y++)if(pair<int,int>{__builtin_popcount((unsigned)y)%(1+j%6),y}<target)rank++;
 return rank;
}
int main(int argc,char**argv){
 ifstream in(argv[1]);int r,reset,edge;in>>r;vector<int>gg(27),steps(r);for(int&g:gg)in>>g;for(int&s:steps)in>>s;in>>reset>>edge;
 ofstream receipt(argv[2]);receipt<<"{\"status\":\"PASS\",\"cases\":[";mt19937 rng(1200007777);
 for(int z=0;z<12;z++){
  Memory en;en.A=2+z%2;en.r=r;copy(gg.begin(),gg.end(),en.groups.begin());copy(steps.begin(),steps.end(),en.steps.begin());en.resetInterval=reset;en.reset49=edge;en.init();en.periods={13};en.ks={0};en.us={1};en.es={1};en.cs={0,1};for(auto&o:en.offsets)o={0};en.enumerate=true;en.deadline=chrono::steady_clock::now()+chrono::seconds(30);
  vector<vector<int>>data(2,vector<int>(2)),crib(2,vector<int>(2,-1)),pt=data;vector<int>tau(27);for(int&a:tau)a=rng()%r;Key held;held.P=13;held.k=0;held.u=1;held.e=1;held.c=rng()%2;en.key=held;en.resetmaps();array<int,83>sig;iota(sig.begin(),sig.end(),0);shuffle(sig.begin(),sig.end(),rng);
  for(int b=0;b<2;b++)for(int t=0;t<2;t++){int a=rng()%en.A;pt[b][t]=a;data[b][t]=sig[literal(a,t?pt[b][t-1]:0,t,held.c,tau,gg,steps,reset,edge)];if(z%3==0&&t==0)crib[b][t]=a;}
  int best=0;Answer witness;array<int,27>wt;auto a=en.run(data,crib,false,best,witness,wt);if(a.status==2)return 10;set<string>got(en.solutionSet.begin(),en.solutionSet.end()),want;
  vector<int>groups;for(int a=0;a<en.A;a++)if(find(groups.begin(),groups.end(),gg[a])==groups.end())groups.push_back(gg[a]);int tsmax=1,strings=1;for(int g:groups)tsmax*=r;for(int i=0;i<4;i++)strings*=en.A;
  for(int c:{0,1})for(int ts=0;ts<tsmax;ts++)for(int text=0;text<strings;text++){
   int v=text;vector<int>aa(4);for(int&x:aa){x=v%en.A;v/=en.A;}v=ts;vector<int>tt(27);for(int g:groups){tt[g]=v%r;v/=r;}array<int,83>q,owner;q.fill(-1);owner.fill(-1);bool ok=true;
   for(int b=0;b<2&&ok;b++)for(int t=0;t<2&&ok;t++){
    int letter=aa[b*2+t];if(crib[b][t]>=0&&crib[b][t]!=letter){ok=false;break;}int x=literal(letter,t?aa[b*2+t-1]:0,t,c,tt,gg,steps,reset,edge);int g=data[b][t];if((q[g]>=0&&q[g]!=x)||(owner[x]>=0&&owner[x]!=g)){ok=false;break;}q[g]=x;owner[x]=g;
   }
   if(ok){ostringstream ss;ss<<c<<'|';for(int a=0;a<en.A;a++)ss<<tt[gg[a]]<<',';ss<<'|';for(int a:aa)ss<<a;ss<<'|';for(int g=0;g<83;g++)if(q[g]>=0)ss<<g<<':'<<q[g]<<',';want.insert(ss.str());}
  }
  if(got!=want){cerr<<"mismatch "<<z<<" got "<<got.size()<<" want "<<want.size()<<endl;return 11;}
  if(z)receipt<<',';receipt<<"{\"case\":"<<z<<",\"complete_solutions\":"<<got.size()<<",\"enumerated_tuples\":"<<strings*2*tsmax<<",\"equal\":true}";
 }
 receipt<<"]}\n";
}
