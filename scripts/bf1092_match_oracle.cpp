// Exact support unit interface for the step1088 native puzzle solver.
#define main bf1092_production_main
#include "bf1092_solver.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream f(argv[1]);ofstream o(argv[2]);int cases;f>>cases;
 for(int k=0;k<cases;k++){int m;f>>m;Solver s;s.V=0;s.MO=0;s.RX=27*83;s.RY=s.RX+1;
  s.bankTask=27;s.matchTask=28;s.queued.resize(29);s.dom.assign(s.RY+1,ALL);
  for(int i=0;i<m;i++){unsigned v;f>>v;s.dom[i]=v;}
  bool ok=s.exactside(0,(Mask(1)<<m)-1);o<<ok;
  for(int i=0;i<m;i++)o<<" "<<(unsigned)s.dom[i];o<<"\n";
 }return 0;
}
