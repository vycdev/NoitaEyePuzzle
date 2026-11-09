// Root legality only for chart variants; no chronological branches or plaintext.
#define RC_ROOT_LIBRARY
#include "rc1214_root.cpp"
int cv(int v,int b,int x){if(!b||v==6)return x;if(v==1)return(b+1)*x%83;if(v==2)return(b+1)*(b+1)*x%83;if(v==5)return mod(power((x+b)%83,81,83)-power(b,81,83),83);int e=2*b+1;while(gcd(e,82)!=1)e++;return(v==3?1:b+1)*power(x,e,83)%83;}
int main(int argc,char**argv){
 if(argc==5&&atoi(argv[3])==-99){ofstream out(argv[2]);out<<"{\"status\":\"PASS\",\"charts\":[";for(int v=1;v<=6;v++){if(v>1)out<<',';out<<'[';for(int b=0;b<9;b++){if(b)out<<',';array<int,83>x;for(int a=0;a<83;a++)x[a]=cv(v,b,a);arrayjson(out,x);}out<<']';}out<<"]}\n";return 0;}
 if(argc!=5)return 2;ifstream in(argv[1]);Root en;double seconds;int fd;in>>seconds>>fd>>en.r>>en.A>>en.carry;en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto&o:en.offsets)o=readvec(in);en.ct=readrows(in);en.crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int&o:en.held.o)in>>o;}in>>en.tauGiven;if(en.tauGiven)for(int&a:en.heldtau)in>>a;if(!in)return 3;en.mode=atoi(argv[3]);int v=atoi(argv[4]);en.prepare();
 for(int b=0;b<9;b++)for(int x=0;x<83;x++)en.charts[b][x]=cv(v,b,x);
 for(int b=0;b<9;b++)for(int ch=0;ch<12;ch++)for(int m=1;m<128;m++){int x=ch*7+__builtin_ctz((unsigned)m);en.clut[b*12+ch][m]=en.clut[b*12+ch][m&(m-1)]|(x<83?Bits(1)<<en.charts[b][x]:0);}
 en.deadline=chrono::steady_clock::now()+chrono::milliseconds((long)(seconds*1000));ofstream out(argv[2]);en.solve(out);
}
