#define main original_main948
#include "jlp948_native.cpp"
#undef main
int main(int argc,char**argv){try{if(argc!=3)return 2;Solver s;s.readinput(argv[1]);s.start=chrono::steady_clock::now();s.rootbefore=s.labeldom;Query q;int state=s.propagate(q);s.rootafter=s.labeldom;s.emit(argv[2],false);return state<0?4:0;}catch(const exception&e){cerr<<e.what()<<"\n";return 3;}}
