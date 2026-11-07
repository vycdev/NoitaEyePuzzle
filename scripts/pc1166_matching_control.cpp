#define main puzzle_main
#include "pc1166_solver.cpp"
#undef main
int main(){n=5;A=2;for(int d0=1;d0<32;d0++)for(int d1=1;d1<32;d1++){State s;s.B={U(d0),U(d1)};U w0=0,w1=0;for(int x=0;x<5;x++)for(int y=0;y<5;y++)if(x!=y&&(d0&(1<<x))&&(d1&(1<<y))){w0|=bit(x);w1|=bit(y);}bool c=false;bool ok=matching(s,c);if(ok!=(bool)w0||(ok&&(s.B[0]!=w0||s.B[1]!=w1))){cerr<<d0<<' '<<d1<<" got "<<ok<<' '<<(long long)s.B[0]<<' '<<(long long)s.B[1]<<" expected "<<(long long)w0<<' '<<(long long)w1<<endl;return 1;}}cout<<"PASS961"<<endl;}
