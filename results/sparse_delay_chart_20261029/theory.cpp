// Exact finite sums: every keyed transposition tape, two independent simulators.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;using V=vector<int>;using P=pair<int,int>;using T=vector<vector<P>>;
struct S{V d,h;int last=-1;};
V ident(int n){V x(n);iota(x.begin(),x.end(),0);return x;}
V inv(V p){V z(p.size());for(int i=0;i<(int)p.size();i++)z[p[i]]=i;return z;}
V bank(S s,const T&t,int r,bool inverse){
 int n=s.d.size();V z=s.d;
 if(inverse){for(int a:s.h)if(a<r)for(auto [x,y]:t[a])for(int &p:z){if(p==x)p=y;else if(p==y)p=x;}}
 else{V q=ident(n);for(int a:s.h)if(a<r)for(auto [x,y]:t[a])swap(q[x],q[y]);for(int i=0;i<n;i++)z[i]=s.d[q[i]];}
 if(s.last>=0){int p=inverse?z[s.last]:find(z.begin(),z.end(),s.last)-z.begin();if(p<r){if(inverse){int other=find(z.begin(),z.end(),r)-z.begin();swap(z[s.last],z[other]);}else swap(z[p],z[r]);}}
 return z;
}
int tick(S &s,int a,const T&t,int r,bool inverse){
 V p=bank(s,t,r,inverse);int c=inverse?find(p.begin(),p.end(),a)-p.begin():p[a];assert(c!=s.last);s.last=c;
 int n=s.d.size(),shift=a==0?1:n-1;V d=s.d;
 for(int i=0;i<n;i++)s.d[i]=inverse?(d[i]-shift+n)%n:d[(i+shift)%n];
 if(!s.h.empty()){rotate(s.h.begin(),s.h.begin()+1,s.h.end());s.h.back()=a;}return c;
}
S start(int n,int w,int r,int side,const T&t,bool inverse){S s{ident(n),V(w,r),-1};if(r==2||side==0)for(int i=0;i<w;i++)tick(s,side,t,r,inverse);return s;}
bool extend(V &f,V &g,int x,int y){if((f[x]>=0&&f[x]!=y)||(g[y]>=0&&g[y]!=x))return false;f[x]=y;g[y]=x;return true;}
bool kernel(const V&a,const V&b){for(int i=0;i<(int)a.size();i++)for(int j=0;j<i;j++)if((a[i]==a[j])!=(b[i]==b[j]))return false;return true;}
int main(){
 uint64_t totalkeys=0,totalwords=0,totalclocks=0;bool first=true;cout<<"{\"status\":\"PASS\",\"cases\":[";
 for(int n=3;n<=7;n++)for(int r=1;r<=2;r++){V ms{max(r+1,n-2),n};sort(ms.begin(),ms.end());ms.erase(unique(ms.begin(),ms.end()),ms.end());for(int m:ms){if(m>n)continue;
 vector<P>pairs;for(int x=0;x<m;x++)for(int y=x+1;y<m;y++)if(x<r||y<r)pairs.emplace_back(x,y);
 for(int k=0;k<=2;k++)for(int w=1;w<=3;w++){
 uint64_t keys=1;for(int j=0;j<r*k;j++)keys*=pairs.size();array<uint64_t,35>surv{};array<uint64_t,32>fs{},rs{},actual{};uint64_t words=0;
 for(uint64_t z=0;z<keys;z++){
  uint64_t u=z;T tapes(r);for(int a=0;a<r;a++)for(int j=0;j<k;j++){tapes[a].push_back(pairs[u%pairs.size()]);u/=pairs.size();}
  S a=start(n,w,r,0,tapes,false),b=start(n,w,r,1,tapes,false),ai=start(n,w,r,0,tapes,true),bi=start(n,w,r,1,tapes,true);V f(n,-1),g(n,-1),x,y;bool live=true;
  for(int l=1;l<=34;l++){
   V p=bank(a,tapes,r,false),q=bank(b,tapes,r,false),pi=inv(bank(ai,tapes,r,true)),qi=inv(bank(bi,tapes,r,true));assert(p==pi&&q==qi);
   if(l<=32){for(int j=0;j<n;j++){fs[l-1]+=p[j]==q[j];if(j<r)rs[l-1]+=p[j]==q[j];}actual[l-1]+=p[(l-1)%r]==q[(l-1)%r];totalclocks++;}
   int c=tick(a,(l-1)%r,tapes,r,false),d=tick(b,(l-1)%r,tapes,r,false);assert(c==tick(ai,(l-1)%r,tapes,r,true)&&d==tick(bi,(l-1)%r,tapes,r,true));x.push_back(c);y.push_back(d);live=live&&extend(f,g,c,d);assert(live==kernel(x,y));surv[l]+=live;
  }
  // Exact recurrence v_{l+1}=sum_a v_l K_a vs enumeration of ALL r^4 words.
  uint64_t count=1;for(int j=0;j<4;j++)count*=r;
  for(uint64_t code=0;code<count;code++){
   S aa=start(n,w,r,0,tapes,false),bb=start(n,w,r,1,tapes,false),ia=start(n,w,r,0,tapes,true),ib=start(n,w,r,1,tapes,true);V ff(n,-1),gg(n,-1),xx,yy;bool ok=true;uint64_t h=code;
   for(int l=0;l<4;l++){int letter=h%r;h/=r;int c=tick(aa,letter,tapes,r,false),d=tick(bb,letter,tapes,r,false);assert(c==tick(ia,letter,tapes,r,true)&&d==tick(ib,letter,tapes,r,true));xx.push_back(c);yy.push_back(d);ok=ok&&extend(ff,gg,c,d);assert(ok==kernel(xx,yy));}words++;
  }
 }
 if(!first)cout<<",";first=false;cout<<"{\"N\":"<<n<<",\"reservoir_sizes\":["<<m<<","<<n-m<<"],\"readers\":"<<r<<",\"k\":"<<k<<",\"w\":"<<w<<",\"legal_pairs\":"<<pairs.size()<<",\"key_tapes\":"<<keys<<",\"word_checks\":"<<words<<",\"survival_numerators\":[";
 for(int l=1;l<=34;l++){if(l>1)cout<<",";cout<<surv[l];}cout<<"],\"fixed_sum\":[";for(int l=0;l<32;l++){if(l)cout<<",";cout<<fs[l];}cout<<"],\"reader_sum\":[";for(int l=0;l<32;l++){if(l)cout<<",";cout<<rs[l];}cout<<"],\"current_reader_agreements\":[";for(int l=0;l<32;l++){if(l)cout<<",";cout<<actual[l];}cout<<"]}";totalkeys+=keys;totalwords+=words;
 }}}cout<<"],\"total_key_tapes\":"<<totalkeys<<",\"total_word_checks\":"<<totalwords<<",\"total_occupancy_clocks\":"<<totalclocks<<",\"mismatches\":0}\n";
}
