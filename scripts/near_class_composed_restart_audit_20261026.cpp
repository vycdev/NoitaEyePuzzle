// Force an early restart to audit learning/trailing against a finite oracle.
#define main composed_program_main
#include "near_class_composed_solver_20261026.cpp"
#undef main
int main(int argc,char**argv){try{if(argc!=4)throw runtime_error("packet output seconds");Wake wake;Solver s(read_input(argv[1]),stod(argv[3]),"");s.restart_at=1;bool sat=s.solve();s.output(argv[2],sat);return 0;}catch(const exception&e){cerr<<e.what()<<'\n';return 2;}}
