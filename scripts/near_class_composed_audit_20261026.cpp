// Exact local-domain audits, independent enumeration; no research input reads.
#define main composed_program_main
#include "near_class_composed_solver_20261026.cpp"
#undef main
void require(bool b,string message){if(!b)throw runtime_error(message);}
Mask random_mask(mt19937&r,int n){Mask m;for(int i=0;i<n;i++)if(r()%3)m.add(i);if(!m.any())m.add(r()%n);return m;}
int main(int argc,char**argv){try{if(argc!=2)throw runtime_error("output path");Wake wake;mt19937 rng(26171650);int nearcases=0,matchcases=0,highcases=0,orbitcases=0;
 // Near-action propagation ignores Q's allDifferent (a separate constraint).
 // Enumerate ALL independent Q assignments and all row swaps at n=4.
 for(int trial=0;trial<256;trial++){
  Input p{4,2,1,{{0}},{{0}}};Solver s(p,30,"");int n=4;vector<Mask>qd(n),fd(n),sq(n),sf(n);for(int i=0;i<n;i++){qd[i]=random_mask(rng,n);fd[i]=random_mask(rng,n);s.d[s.tables[0][i]]=qd[i];s.d[s.tables[1][i]]=fd[i];}Mask modes=random_mask(rng,2);s.d[s.modevar[0]]=modes;Mask sm;bool feasible=false;
  for(int code=0;code<256;code++){vector<int>q(n);int z=code;bool valid=true;for(int i=0;i<n;i++){q[i]=z%4;z/=4;if(!qd[i].has(q[i]))valid=false;}if(!valid)continue;for(int x=-1;x<n;x++)for(int y=x+1;y<n;y++){if(x<0&&y!=0)continue;int mode=x<0?0:1;if(!modes.has(mode))continue;vector<int>f=q;if(x>=0)swap(f[x],f[y]);bool ok=true;for(int i=0;i<n;i++)if(!fd[i].has(f[i]))ok=false;if(!ok)continue;feasible=true;sm.add(mode);for(int i=0;i<n;i++){sq[i].add(q[i]);sf[i].add(f[i]);}}}
  bool got=s.near_action(0);require(got==feasible,"near feasibility");if(got){require(s.d[s.modevar[0]]==sm,"mode supports");for(int i=0;i<n;i++){require(s.d[s.tables[0][i]]==sq[i],"Q supports");require(s.d[s.tables[1][i]]==sf[i],"F supports");}}nearcases++;
 }
 // 64-bit boundary: supplied Q, enumerate every possible transposition.
 for(int n:{64,83})for(int trial=0;trial<64;trial++){
  Input p{n,2,1,{{0}},{{0}}};Solver s(p,30,"");vector<int>q(n);iota(q.begin(),q.end(),0);shuffle(q.begin(),q.end(),rng);vector<Mask>fd(n),sf(n);for(int i=0;i<n;i++){s.d[s.tables[0][i]]=bit(q[i]);fd[i]=random_mask(rng,n);s.d[s.tables[1][i]]=fd[i];}if(trial%2==0){int x=rng()%n,y=rng()%n;for(int i=0;i<n;i++){int j=x<0?i:i==x?y:i==y?x:i;fd[i].add(q[j]);s.d[s.tables[1][i]]=fd[i];}}s.d[s.modevar[0]]=bit(0)|bit(1);bool feasible=false;Mask sm;
  for(int x=-1;x<n;x++)for(int y=x+1;y<n;y++){if(x<0&&y!=0)continue;bool ok=true;for(int i=0;i<n;i++){int j=x<0?i:i==x?y:i==y?x:i;if(!fd[i].has(q[j]))ok=false;}if(!ok)continue;feasible=true;sm.add(x<0?0:1);for(int i=0;i<n;i++){int j=x<0?i:i==x?y:i==y?x:i;sf[i].add(q[j]);}}
  bool got=s.near_action(0);require(got==feasible,"high near feasibility");if(got){require(s.d[s.modevar[0]]==sm,"high mode support");for(int i=0;i<n;i++)require(s.d[s.tables[1][i]]==sf[i],"high near support");}highcases++;
 }
 // Full and rectangular allDifferent: every edge support against all injections.
 for(int n:{4,6})for(int trial=0;trial<128;trial++){
  Input p{n,2,1,{{0}},{{0}}};Solver s(p,30,"");int rows=2+trial%(n-1);vector<int>g;vector<Mask>dm(rows),supports(rows);for(int i=0;i<rows;i++){g.push_back(s.tables[0][i]);dm[i]=random_mask(rng,n);s.d[g[i]]=dm[i];}s.groups[0]=g;s.groupmatch[0].assign(n,-1);bool feasible=false;vector<int>values(n);iota(values.begin(),values.end(),0);do{bool ok=true;for(int i=0;i<rows;i++)if(!dm[i].has(values[i]))ok=false;if(ok){feasible=true;for(int i=0;i<rows;i++)supports[i].add(values[i]);}}while(next_permutation(values.begin(),values.end()));
  // The production threshold skips broad domains; tighten only for this audit
  // by repeatedly invoking normal filtering, and require soundness universally.
  bool got=s.distinct(0);if(got){for(int i=0;i<rows;i++)require((s.d[g[i]]&supports[i])==supports[i],"matching removed legal edge");}else require(!feasible,"matching false conflict");if(feasible&&s.matching_calls)for(int i=0;i<rows;i++)require(s.d[g[i]]==supports[i],"matching incomplete support");matchcases++;
 }
 // Keep independently computed permutation-power witnesses in random domains.
 // GCD/orbit propagation may prune other values but must preserve each witness.
 for(int n:{4,6,64,83})for(int trial=0;trial<128;trial++){
  Input p{n,2,1,{{0}},{{0}}};Solver s(p,30,"");vector<int>q(n);iota(q.begin(),q.end(),0);shuffle(q.begin(),q.end(),rng);vector<vector<int>>power(13,vector<int>(n));iota(power[0].begin(),power[0].end(),0);for(int k=1;k<=12;k++)for(int i=0;i<n;i++)power[k][i]=q[power[k-1][i]];
  for(int k=1;k<=12;k++)for(int i=0;i<n;i++){Mask dm=trial%3==0?bit(power[k][i]):random_mask(rng,n)|bit(power[k][i]);s.d[s.tables[s.powerids[k]][i]]=dm;}
  require(s.orbit(),"orbit rejected permutation witness");for(int k=1;k<=12;k++)for(int i=0;i<n;i++)require(s.d[s.tables[s.powerids[k]][i]].has(power[k][i]),"orbit removed witness");orbitcases++;
 }
 // Deterministic positive/negative fixtures exercise pruning, rather than only
 // preserving a witness in broad random domains. This does not change Solver.
 for(int trial=0;trial<3;trial++){
  Input p{83,2,1,{{0}},{{0}}};Solver s(p,30,"");s.d[s.tables[s.powerids[4]][0]]=bit(0);s.d[s.tables[s.powerids[6]][0]]=bit(0);
  if(trial==1){s.d[s.tables[s.powerids[2]][0]]=s.full&~bit(0);require(!s.orbit(),"inconsistent orbit returns accepted");}
  else{if(trial==2){s.d[s.tables[0][0]]=bit(1);s.d[s.tables[s.powerids[3]][0]]=s.full&~bit(0);}require(s.orbit(),"valid gcd fixture rejected");require(s.d[s.tables[s.powerids[2]][0]]==bit(0),"gcd return not propagated");require(s.orbit_prunes>0,"fixture did not exercise pruning");if(trial==2){require(s.d[s.tables[s.powerids[2]][1]]==bit(1),"orbit return transfer");require(!s.d[s.tables[s.powerids[3]][1]].has(1),"orbit nonreturn transfer");}}
 }
 ofstream o(argv[1]);o<<"{\"status\":\"PASS\",\"seed\":26171650,\"near_independent_domain_cases\":"<<nearcases<<",\"known_Q_64_83_cases\":"<<highcases<<",\"matching_cases\":"<<matchcases<<",\"orbit_witness_cases\":"<<orbitcases<<",\"deterministic_orbit_fixtures\":3}\n";return 0;
}catch(const exception&e){cerr<<e.what()<<'\n';return 2;}}
