// Read-only use of the unchanged972 engine to verify a supplied puzzle key.
// No word or glyph name is searched here: all six coordinates are supplied.
#include "fnc972_engine.cpp"
extern "C" int verify_key980(int A,int rule,const int*l,const int*ct,
                            const int*pt,const int*w,const int*q){
 Search s;s.N=83;s.A=A;s.rule=rule;s.B=9;s.pt[0]=0;
 copy(w,w+6,s.w);fill(s.bank,s.bank+83,-1);
 for(int a=0;a<A;a++)s.bank[83*a/A]=a;
 for(int a=0;a<min(A,14);a++)s.supports[0].push_back(83*a/A);
 for(int p=0;p<83&&s.supports[1].size()<13;p++)if(s.bank[p]<0)s.supports[1].push_back(p);
 for(auto&v:s.supports)for(int p:v)s.support[p]=true;
 int off=0;
 for(int b=0;b<9;b++){s.off[b]=off;s.len[b]=l[b];off+=l[b];}
 copy(pt,pt+off,s.pt);
 int checked=0;
 for(int b=0;b<9;b++)for(int t=0;t<l[b];t++){
  int site=-1;unsigned missing=s.backward(b,t,pt[s.off[b]+t],63,site);
  if(missing||site!=q[ct[s.off[b]+t]])return -1;
  checked++;
 }
 return checked;
}
