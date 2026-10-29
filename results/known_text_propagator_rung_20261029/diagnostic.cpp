// Post-seal implementation control only. Production never accepts a key file.
#define main step187_production_main
#include "solver.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=4)return 2;
 Solver s;s.start=s.lastReceipt=chrono::steady_clock::now();
 ifstream p(argv[1]),k(argv[2]);int en,B;
 p>>s.n>>s.A>>s.m>>s.cycle>>s.cap>>en>>s.restartBase>>B;s.enumerate=false;
 for(int j=0;j<B;j++){int len;p>>len;Body b;b.pt.resize(len);b.ct.resize(len);for(int&x:b.pt)p>>x;for(int&x:b.ct)p>>x;s.bodies.push_back(b);}
 vector<int>r(s.A),S(s.n),inv(s.n);vector<vector<int>>u(s.A,vector<int>(s.n));
 for(int&x:r)k>>x;for(int&x:S)k>>x;for(auto&row:u)for(int&x:row)k>>x;
 if(!p||!k)return 3;
 for(int i=0;i<s.n;i++)inv[S[i]]=i;
 s.build();bool ok=true;
 for(int a=0;a<s.A;a++)ok=s.restrictTo(s.R[a],bit(r[a]))&&ok;
 for(int i=0;i<s.n;i++)ok=s.restrictTo(s.S[i],bit(S[i]))&&ok;
 for(int a=0;a<s.A;a++)for(int i=0;i<s.n;i++){
  ok=s.restrictTo(s.U[a][i],bit(u[a][i]))&&ok;
  ok=s.restrictTo(s.T[a][i],bit(inv[u[a][i]]))&&ok;
 }
 if(ok)ok=s.propagate(true);
 bool replay=ok&&s.replay();
 ofstream o(argv[3]);o<<"{\"accepted\":"<<(ok?"true":"false")<<",\"replay\":"<<(replay?"true":"false")<<",\"timed_out\":"<<(s.timed?"true":"false")<<",\"seconds\":"<<s.seconds()<<",\"prunes_by_class\":[";
 for(int i=0;i<6;i++)o<<(i?",":"")<<s.failures[i];o<<"]}\n";
}
