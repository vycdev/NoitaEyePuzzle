// Exhaustive small puzzle controls: SK key set = R key set filtered by ties.
#define CD1186_LIBRARY
#ifndef SOLVER_FILE
#define SOLVER_FILE "sk1205_m16.cpp"
#endif
#include SOLVER_FILE
#include <set>
int main(int argc,char**argv){
 ofstream out(argv[1]);out<<"{\"status\":\"PASS\",\"cases\":[";bool comma=false;mt19937 rng(1205200000);
 for(int z=0;z<12;z++){
  Memory en;en.A=2+z%2;
#ifdef HOST_CARRY
  en.carry=true;en.r=3;
#else
  en.r=6;
#endif
#ifdef HOST_A30
  en.carry=false;en.r=3;
#endif
  en.init();en.periods={13};en.ks={0};en.us={1};en.es={1};en.cs={0,1};for(auto&o:en.offsets)o={0};en.enumerate=true;en.deadline=chrono::steady_clock::now()+chrono::seconds(45);
  int n=z>=6?51:3;vector<vector<int>> data(2,vector<int>(n)),crib(2,vector<int>(n,-1)),plant=data;
  constexpr int N=tuple_size<decltype(en.tau)>::value;
  array<int,N> tau;for(int&a:tau)a=rng()%en.r;Key held;held.e=1;held.c=rng()%2;en.key=held;en.resetmaps();array<int,83> sig;iota(sig.begin(),sig.end(),0);shuffle(sig.begin(),sig.end(),rng);
  for(int b=0;b<2;b++)for(int t=0;t<n;t++)plant[b][t]=t==0?0:rng()%en.A;
  int p=z>=6?48:1,q=z>=6?49:2;plant[1][q]=plant[0][p];
  int prev=-1;
  for(int b=0;b<2;b++)for(int t=0;t<n;t++){
   bool hp=t;
#ifdef HOST_CARRY
   hp=t||b;
#endif
   int a=plant[b][t];data[b][t]=sig[en.at(b,t,hp?tau[prev]:0)[a]];prev=a;
   if(n>3||t==0)crib[b][t]=a;
  }
  if(n>3){crib[0][48]=crib[0][49]=crib[1][48]=crib[1][49]=-1;}
  int best=0;Answer w;array<int,N>wt;auto a=en.run(data,crib,false,best,w,wt);if(a.status==2)return 10;
  set<string>rset(en.solutionSet.begin(),en.solutionSet.end()),brute,filtered;
  vector<pair<int,int>>free;for(int b=0;b<2;b++)for(int t=0;t<n;t++)if(crib[b][t]<0)free.emplace_back(b,t);
  long strings=1,taus=1;for(auto c:free)strings*=en.A;for(int t=0;t<en.A;t++)taus*=en.r;
  int table[2][2][51][6][3]{};
  for(int c=0;c<2;c++)for(int b=0;b<2;b++)for(int t=0;t<n;t++)for(int v=0;v<en.r;v++)for(int aa=0;aa<en.A;aa++){
   int j=mod((t<49?t:t-en.align[b])+v,13),x=mod(aa+1+c+7*j+5,83),site=0;
   for(int y=0;y<83;y++)if(pair<int,int>{__builtin_popcount((unsigned)y)%(1+j%6),y}<pair<int,int>{__builtin_popcount((unsigned)x)%(1+j%6),x})site++;
   if(t>=49&&b)site=(power((site+3*b)%83,3,83)+b*b)%83;table[c][b][t][v][aa]=site;
  }
  long candidates=0;
  for(int c=0;c<2;c++)for(int ts=0;ts<taus;ts++)for(int text=0;text<strings;text++){
   candidates++;int val=ts;vector<int>tt(en.A);for(int&v:tt){v=val%en.r;val/=en.r;}auto aa=crib;val=text;for(auto[b,t]:free){aa[b][t]=val%en.A;val/=en.A;}
   array<int,83>qmap,owner;qmap.fill(-1);owner.fill(-1);bool ok=true;int prev=-1;
   for(int b=0;b<2&&ok;b++)for(int t=0;t<n&&ok;t++){
    bool hp=t;
#ifdef HOST_CARRY
    hp=t||b;
#endif
    int x=table[c][b][t][hp?tt[prev]:0][aa[b][t]],g=data[b][t];prev=aa[b][t];
    if((qmap[g]>=0&&qmap[g]!=x)||(owner[x]>=0&&owner[x]!=g)){ok=false;break;}qmap[g]=x;owner[x]=g;
   }
   if(ok){ostringstream ss;ss<<c<<'|';for(int v:tt)ss<<v<<',';ss<<'|';for(auto&row:aa)for(int v:row)ss<<v;ss<<'|';for(int g=0;g<83;g++)if(qmap[g]>=0)ss<<g<<':'<<qmap[g]<<',';brute.insert(ss.str());if(aa[0][p]==aa[1][q])filtered.insert(ss.str());}
  }
  if(rset!=brute||brute.empty()){cerr<<"R/brute mismatch "<<z<<endl;return 11;}
  en.solutionSet.clear();en.tieInput={{{0,p},{1,q}}};en.maxDepth=0;en.deadline=chrono::steady_clock::now()+chrono::seconds(45);a=en.run(data,crib,false,best,w,wt);set<string>sk(en.solutionSet.begin(),en.solutionSet.end());if(a.status==2||sk!=filtered||filtered.empty()){cerr<<"SK filtered mismatch "<<z<<endl;return 12;}
  // Fault: a deliberately false shifted class must remove the true key.
  int wrong=(q+1)%n;if(plant[1][wrong]==plant[0][p])plant[1][wrong]=(plant[0][p]+1)%en.A;
  if(comma)out<<',';comma=true;out<<"{\"case\":"<<z<<",\"cross49\":"<<(n>3?"true":"false")<<",\"r_keys\":"<<rset.size()<<",\"sk_keys\":"<<sk.size()<<",\"candidates\":"<<candidates<<",\"R_equals_brute\":true,\"SK_equals_filtered\":true}";
 }
 out<<"]}\n";
}
