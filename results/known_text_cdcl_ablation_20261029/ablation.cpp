// Only input plumbing differs. Search body copied verbatim from frozen v2.
#define main old_main
#include "solver_v2.cpp"
#undef main
struct FixedSolver:Solver{vector<int>fixedR,fixedS;string runFixed(){
  build();
  for(int i=0;i<(int)fixedR.size();i++)restrictTo(R[i],bit(fixedR[i]));
  for(int i=0;i<(int)fixedS.size();i++)restrictTo(S[i],bit(fixedS[i]));for(Bits d:dom)if(!d){++failures[0];return "UNSAT";}
  if(!propagate(true))return timed?"UNKNOWN":"UNSAT";
  rootDomains=dom;
  for(int v=0;v<(int)dom.size();v++){
   if(kind[v]>=0){++keyCounts[kind[v]];rootKeyFixed[kind[v]]+=single(dom[v]);rootKeyValues[kind[v]]+=pop(dom[v]);}
   else{rootPathFixed+=single(dom[v]);rootPathValues+=pop(dom[v]);}
  }
  trail.clear();uint64_t nextBudget=restartBase;nodeLimit=enumerate?UINT64_MAX:nextBudget;
  while(true){
   int r=dfs();if(r==1)return "SAT";if(r==0)return enumerate?"ENUMERATED":"UNSAT";
   if(timed)return "UNKNOWN";
   ++restarts;restartHit=false;decisions.clear();undo(0);dom=rootDomains;
   for(int c=0;c<(int)cs.size();c++)enqueue(c);for(int v=0;v<(int)dom.size();v++)varenqueue(v);
   // Geometric node allowance, bounded per restart. Clauses persist.
   nextBudget=min<uint64_t>(nextBudget*2,32768);nodeLimit=nodes+nextBudget;
  }

}};
int main(int argc,char**argv){
 if(argc!=5)return 2;FixedSolver s;s.start=s.lastReceipt=chrono::steady_clock::now();
 ifstream f(argv[1]),k(argv[2]);int en,B,nr,ns;
 f>>s.n>>s.A>>s.m>>s.cycle>>s.cap>>en>>s.restartBase>>B;s.enumerate=en;
 for(int j=0;j<B;j++){int len;f>>len;Body b;b.pt.resize(len);b.ct.resize(len);for(int&x:b.pt)f>>x;for(int&x:b.ct)f>>x;s.bodies.push_back(b);}
 k>>nr>>ns;s.fixedR.resize(nr);s.fixedS.resize(ns);for(int&x:s.fixedR)k>>x;for(int&x:s.fixedS)k>>x;
 if(!f||!k)return 3;s.progressPath=argv[4];string status=s.runFixed();s.output(argv[3],status);return s.reason.empty()?0:5;
}
