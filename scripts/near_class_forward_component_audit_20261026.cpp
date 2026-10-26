// Development diagnostic only: release selected T_b from a supplied full key.
// Compile with -DAUDIT_KIND=0 (direct), 1 (composed), or 2 (forward).
#include <sstream>
#define main historical_solver_main
#if AUDIT_KIND == 0
#include "near_class_propagator_20261026.cpp"
#elif AUDIT_KIND == 1
#include "near_class_composed_solver_20261026.cpp"
#else
#include "near_class_forward_solver_20261026.cpp"
#endif
#undef main
int main(int argc,char**argv){try{
 if(argc<6)throw runtime_error("packet output seconds fullkey comma-separated-release-letters [mode]");
 Wake wake;
#if AUDIT_KIND == 2
 Solver s(input(argv[1]),stod(argv[3]),argv[4]);
#else
 Solver s(read_input(argv[1]),stod(argv[3]),argv[4]);
#endif
 string list=argv[5];for(char&x:list)if(x==',')x=' ';istringstream parser(list);int b;
 while(parser>>b){if(b<0||b>=s.a)throw runtime_error("release letter");
#if AUDIT_KIND == 2
  s.ta[b]=s.tb[b]=-2;
#else
  for(int v:s.tables[b+1])s.d[v]=s.full;
#endif
 }
 bool sat;
#if AUDIT_KIND == 2
 sat=(argc>6&&string(argv[6])=="lazy")?s.next(0,0):s.eager();
#elif AUDIT_KIND == 1
 sat=s.solve();
#else
 sat=s.search();
#endif
 s.output(argv[2],sat);return 0;
 }catch(const exception&e){cerr<<e.what()<<'\n';return 2;}}
