// Ungapped all-diagonal local likelihood scanner; synthetic or frozen inputs only.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
struct Win {int id,i,j,s,e,off; double score; int both,bad,ident;};
struct Edge {int i,j,a,b,w; float f[7];};
static_assert(sizeof(Edge)==48);
int bin(int d){return d<=3?0:d<=7?1:d<=15?2:3;}
int outcome(int a,int b){return a?(b?1:2):(b?3:0);}
bool better(const Win&a,const Win&b){if(abs(a.score-b.score)>1e-10)return a.score>b.score; if(a.e-a.s!=b.e-b.s)return a.e-a.s<b.e-b.s;return a.s<b.s;}
int main(int argc,char**argv){
 if(argc!=4)return 2;ifstream in(argv[1]);int mode=atoi(argv[3]),n;in>>n;
 vector<vector<int>> S(n);vector<int>cut(n);for(int i=0;i<n;i++){int L;in>>L>>cut[i];S[i].resize(L);for(int&v:S[i])in>>v;}
 double w[4][4];for(auto&r:w)for(double&v:r)in>>v;if(!in)return 3;
 ofstream wo(string(argv[2])+".windows"),eo(string(argv[2])+".edges",ios::binary);wo.precision(12);
 int wid=0;long edges=0;
 for(int i=0;i<n;i++)for(int j=i;j<n;j++){
  const auto&x=S[i];const auto&y=S[j];
  for(int off=(i==j?8:1-int(x.size()));off<int(y.size());off++){
   int lo=max({cut[i],cut[j]-off,0,-off}),hi=min(int(x.size()),int(y.size())-off),N=hi-lo;if(N<12)continue;
   vector<Win> all;vector<int>bs(N,-1),be(N+1,-1);
   for(int s=lo;s+12<=hi;s++){
    double score=0;int both=0,bad=0,ident=0;
    for(int t=s;t<min(hi,s+64);t++){
     ident+=x[t]==y[t+off];
     for(int d=2;d<=min(31,t-s);d++){
      int z=outcome(x[t]==x[t-d],y[t+off]==y[t+off-d]);score+=w[bin(d)][z];both+=z==1;bad+=z>=2;
     }
     if(t-s+1<12||score<=0)continue;
     Win q{0,i,j,s,t+1,off,score,both,bad,ident};int idx=all.size();all.push_back(q);
     if(bs[s-lo]<0||better(q,all[bs[s-lo]]))bs[s-lo]=idx;
     if(be[t+1-lo]<0||better(q,all[be[t+1-lo]]))be[t+1-lo]=idx;
    }
   }
   vector<Win> chosen;vector<int>best(N,-1);
   for(int k=0;k<int(all.size());k++){
    auto q=all[k];bool a=bs[q.s-lo]==k,b=be[q.e-lo]==k;if(mode==0?!(a&&b):!(a||b))continue;
    q.id=wid++;int idx=chosen.size();chosen.push_back(q);
    wo<<q.id<<' '<<i<<' '<<j<<' '<<q.s<<' '<<q.e<<' '<<off<<' '<<q.score<<' '<<q.both<<' '<<q.bad<<' '<<q.ident<<'\n';
    for(int t=q.s;t<q.e;t++)if(best[t-lo]<0||better(q,chosen[best[t-lo]]))best[t-lo]=idx;
   }
   for(int t=lo;t<hi;t++)if(best[t-lo]>=0){
    const Win&q=chosen[best[t-lo]];double col=0;
    for(int u=max(q.s,t-31);u<min(q.e,t+32);u++)if(abs(u-t)>=2)col+=w[bin(abs(u-t))][outcome(x[t]==x[u],y[t+off]==y[u+off])];
    double L=q.e-q.s;Edge e{i,j,t,t+off,q.id,{float(q.score),float(q.score/L),float(col),float(log(L)),float(q.ident/L),float(q.bad/L),float(q.both/L)}};
    eo.write(reinterpret_cast<char*>(&e),sizeof(e));edges++;
   }
  }
 }
 cout<<"{\"windows\":"<<wid<<",\"edges\":"<<edges<<"}"<<endl;
}
