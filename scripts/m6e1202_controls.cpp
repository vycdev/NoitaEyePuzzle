// Complete reduced M1 puzzle solution sets; independent literal enumerator.
#define CD1186_LIBRARY
#ifndef SOLVER_FILE
#define SOLVER_FILE "m6e1202_c.cpp"
#endif
#include SOLVER_FILE
#include <set>
int main(int argc,char**argv){
 ofstream out(argv[1]);out<<"{\"status\":\"PASS\",\"cases\":[";bool comma=false;mt19937 rng(1202100200);
 for(int r:{6})for(int z=0;z<12;z++){
  Memory en;en.A=2+z%2;en.r=r;en.init();en.periods={13};en.ks={0};en.us={1};en.es={1};en.cs={0,1};for(auto&o:en.offsets)o={0};en.enumerate=true;en.deadline=chrono::steady_clock::now()+chrono::seconds(30);
  int n=z%2?51:2;vector<vector<int>> data(2,vector<int>(n)),crib(2,vector<int>(n,-1)),plant=data;
  array<int,27> tau;for(int&a:tau)a=rng()%r;Key held;held.e=1;held.c=rng()%2;en.key=held;en.resetmaps();array<int,83> sig;iota(sig.begin(),sig.end(),0);shuffle(sig.begin(),sig.end(),rng);
  for(int b=0;b<2;b++)for(int t=0;t<n;t++){int a=(t==0?0:rng()%en.A);plant[b][t]=a;data[b][t]=sig[en.at(b,t,t?tau[plant[b][t-1]]:0)[a]];if(n>2||t==0)crib[b][t]=a;}
  if(n>2){crib[0][48]=crib[0][49]=crib[1][48]=crib[1][49]=-1;}
  int best=0;Answer w;array<int,27>wt;auto a=en.run(data,crib,false,best,w,wt);if(a.status==2){cerr<<"unreachable cap "<<r<<' '<<z;return 10;}
  set<string>got(en.solutionSet.begin(),en.solutionSet.end()),want;
  vector<pair<int,int>>free;for(int b=0;b<2;b++)for(int t=0;t<n;t++)if(crib[b][t]<0)free.emplace_back(b,t);
  long strings=1,taus=1;for(auto c:free)strings*=en.A;for(int t=0;t<en.A;t++)taus*=r;
  int table[2][2][51][6][3]{};
  // Independent numerical physical chart, no phaseTable/at lookup.
  for(int c=0;c<2;c++)for(int b=0;b<2;b++)for(int t=0;t<n;t++)for(int v=0;v<r;v++)for(int aa=0;aa<en.A;aa++){
   int j=mod((t<49?t:t-en.align[b])+v,13);int x=mod(aa+1+c+7*j+5,83);int site=0;
   for(int y=0;y<83;y++)if(pair<int,int>{__builtin_popcount((unsigned)y)%(1+j%6),y}<pair<int,int>{__builtin_popcount((unsigned)x)%(1+j%6),x})site++;
   if(t>=49&&b)site=(power((site+3*b)%83,3,83)+b*b)%83;table[c][b][t][v][aa]=site;
  }
  long candidates=0;
  for(int c=0;c<2;c++)for(int ts=0;ts<taus;ts++)for(int text=0;text<strings;text++){
   candidates++;int val=ts;vector<int>tt(en.A);for(int&v:tt){v=val%r;val/=r;}auto aa=crib;val=text;for(auto[b,t]:free){aa[b][t]=val%en.A;val/=en.A;}
   array<int,83>q,owner;q.fill(-1);owner.fill(-1);bool ok=true;
   for(int b=0;b<2&&ok;b++)for(int t=0;t<n&&ok;t++){
    int x=table[c][b][t][t?tt[aa[b][t-1]]:0][aa[b][t]],g=data[b][t];
    if((q[g]>=0&&q[g]!=x)||(owner[x]>=0&&owner[x]!=g)){ok=false;break;}q[g]=x;owner[x]=g;
   }
   if(ok){ostringstream ss;ss<<c<<'|';for(int v:tt)ss<<v<<',';ss<<'|';for(auto&row:aa)for(int v:row)ss<<v;ss<<'|';for(int g=0;g<83;g++)if(q[g]>=0)ss<<g<<':'<<q[g]<<',';want.insert(ss.str());}
  }
  if(got!=want||want.empty()){cerr<<"keyset mismatch "<<r<<' '<<z<<" got "<<got.size()<<" want "<<want.size()<<endl;return 11;}
#ifdef PM_MUTANT
  for(int mode=1;mode<=2;mode++){Memory mutant;mutant.A=en.A;mutant.r=r;mutant.init();mutant.periods=en.periods;mutant.ks=en.ks;mutant.us=en.us;mutant.es=en.es;mutant.cs=en.cs;mutant.offsets=en.offsets;mutant.enumerate=true;mutant.overprune=mode;mutant.deadline=en.deadline;best=0;auto m=mutant.run(data,crib,false,best,w,wt);
  set<string>bad(mutant.solutionSet.begin(),mutant.solutionSet.end());if(m.status==2||bad==want){cerr<<"mutant not caught";return 12;}}
#endif
  if(comma)out<<',';comma=true;out<<"{\"r\":"<<r<<",\"case\":"<<z<<",\"cells\":"<<2*n<<",\"complete_keys\":"<<got.size()<<",\"enumerated_candidates\":"<<candidates<<",\"equal_brute\":true,\"keyset\":[";bool keycomma=false;for(auto&ss:got){if(keycomma)out<<',';keycomma=true;out<<'"'<<ss<<'"';}out<<"]}";
 }
 out<<"],\"faults\":[";
 for(int r:{6})for(int z=0;z<2;z++){
  // At BOS tau=0. Every legal AF source table is injective. Thus equal
  // source letters iff equal glyphs; these two faults violate both directions.
  Memory en;en.r=r;en.init();en.periods={13};en.ks={0};en.us={1};en.es={1};en.cs={0};for(auto&o:en.offsets)o={0};en.deadline=chrono::steady_clock::now()+chrono::seconds(5);int best=0;Answer w;array<int,27>wt;
  auto ct=z?vector<vector<int>>{{0},{1}}:vector<vector<int>>{{0},{0}};
  auto cr=z?vector<vector<int>>{{0},{0}}:vector<vector<int>>{{0},{1}};
  auto a=en.run(ct,cr,false,best,w,wt);if(a.status!=0)return 13;
  if(z)out<<',';out<<"{\"r\":"<<r<<",\"fault\":"<<z<<",\"status\":\"UNSAT\",\"independent_injective_BOS_proof\":true}";
 }
 out<<"],\"overprune_mutant_caught\":";
#ifdef PM_MUTANT
 out<<"true";
#else
 out<<"null";
#endif
 out<<"}\n";
}
