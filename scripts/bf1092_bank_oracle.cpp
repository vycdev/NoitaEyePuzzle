// Independent bank-domain unit interface for the step1092 puzzle solver.
#define main bf1092_production_main
#include "bf1092_solver.cpp"
#undef main
Mask rd(ifstream&f){unsigned long long lo,hi;f>>lo>>hi;return Mask(lo)|(Mask(hi)<<64);}
void wr(ofstream&f,Mask v){f<<" "<<(uint64_t)v<<" "<<(uint64_t)(v>>64);}
int main(int argc,char**argv){if(argc!=3)return 2;ifstream f(argv[1]);ofstream o(argv[2]);int cases;f>>cases;
for(int t=0;t<cases;t++){Solver s;s.V=27;s.MO=27;s.RX=27+27*83;s.RY=s.RX+1;s.AX=s.RY+1;s.AY=s.AX+1;s.bankTask=27;s.matchTask=28;s.queued.resize(29);s.adj.resize(27);s.dom.assign(s.AY+1,ALL);
for(int j=0;j<27;j++){s.B[j]=j;s.dom[j]=rd(f);}s.dom[s.AX]=rd(f);s.dom[s.AY]=rd(f);s.dom[s.RX]=rd(f);s.dom[s.RY]=rd(f);
for(int a=0;a<27;a++)for(int p=0;p<83;p++)s.dom[s.mid(a,p)]=bit(p);
bool ok=s.bank();o<<ok;if(ok){for(int j=0;j<27;j++)wr(o,s.dom[j]);wr(o,s.xp);wr(o,s.yp);}o<<"\n";}return 0;}
