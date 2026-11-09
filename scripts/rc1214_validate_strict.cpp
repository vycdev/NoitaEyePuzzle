#define RC_ROOT_LIBRARY
#include "rc1214_root_strict.cpp"

int main(int argc,char**argv){
 if(argc!=4)return 2;ifstream in(argv[3]);int n;in>>n;ofstream out(argv[2]);out<<"{\"status\":\"PASS\",\"rows\":[";
 for(int i=0;i<n;i++){
  Root en;double seconds;int fd;in>>en.mode>>seconds>>fd>>en.r>>en.A>>en.carry;en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto&o:en.offsets)o=readvec(in);en.ct=readrows(in);en.crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int&o:en.held.o)in>>o;}in>>en.tauGiven;if(en.tauGiven)for(int&a:en.heldtau)in>>a;int ng;in>>ng;for(int j=0;j<ng;j++){int z;in>>z;for(int q=0;q<2*z;q++){int v;in>>v;}}if(!in)return 3;en.prepare();en.deadline=chrono::steady_clock::now()+chrono::seconds(20);if(i)out<<',';en.solve(out);
 }out<<"]}\n";
}
