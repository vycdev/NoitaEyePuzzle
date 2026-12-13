// Independent cost check by advancing across aligned source slices.
// Charts indexed by unclocked output, each row a list of source labels.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <algorithm>
#include <vector>
#include <array>
#include <cassert>
#include <ctime>
using namespace std;
using Byte=unsigned char;
Byte chart[64][41][82],indexOf[64][41][82];
double logcost[2][1<<20];
constexpr int lens[]={98,102,117,101,136,123,118,119,113};
struct Record{
    double gap=150.0;
    int p=-1,q=-1,l=-1,j=-1,i=-1;
};
int main(){
    auto start=clock();
    assert(fread(chart,1,sizeof(chart),stdin)==sizeof(chart));
    for(int k=0;k<64;++k)for(int t=0;t<41;++t)
        for(int z=0;z<82;++z)indexOf[k][t][chart[k][t][z]]=z;
    assert(fread(logcost,1,sizeof(logcost),stdin)==sizeof(logcost));
    int slot[136];
    fill(slot,slot+136,-1);
    for(int a=0;a<9;++a)slot[lens[a]-1]=a;
    for(int band=0;band<4;++band){
        Record best[9];
        int rows=getchar();
        long long checks=0,passed=0;
        for(int j=0;j<rows;++j){
            int n=0;
            assert(fread(&n,sizeof(n),1,stdin)==1);
            vector<Byte> r(n);
            assert(fread(r.data(),1,n,stdin)==n);
            vector<double> exact(n),budget(n);
            for(int i=3;i<n;++i){
                int idx=r[i-3]+32*r[i-2]+1024*r[i-1]+32768*r[i];
                exact[i]=exact[i-1]+logcost[band/2][idx];
            }
            for(int i=0;i+98<=n;++i)budget[i]=exact[min(i+135,n-1)]-exact[i+2]+150.001;
            for(int q=0;q<64;++q) for(int p=0;p<64;++p) if(q!=p){
                Byte substitution[136][29];
                for(int t=1;t<=135;++t)for(int x=0;x<29;++x)
                    substitution[t][x]=min(31,int(chart[q][(t-1)%41][indexOf[p][(t-1)%41][x]]));
                for(int i=0;i+98<=n;++i){
                    ++checks;
                    double a=0,b=0;
                    unsigned int hist=0;
                    for(int t=1;t<=135 && t+i<n;++t){
                        hist=(hist>>5)+(unsigned(substitution[t][r[i+t]])<<15);
                        if(t<4)continue;
                        a+=logcost[0][hist];
                        b+=logcost[1][hist];
                        if(a>budget[i] && b>budget[i]) break;
                        int ix=slot[t];
                        if(ix<0)continue;
                        ++passed;
                        double diff=min(a,b)-(exact[t+i]-exact[i+2]);
                        if(diff<best[ix].gap)best[ix]={diff,p,q,int(b<a),j,i};
                    }
                }
            }
        }
        printf("B %d %lld %lld %.6f\n",band,checks,passed,double(clock()-start)/CLOCKS_PER_SEC);
        for(auto rec:best)printf("%.10f %d %d %d %d %d\n",rec.gap,rec.p,rec.q,rec.l,rec.j,rec.i);
        fflush(stdout);
    }
}
