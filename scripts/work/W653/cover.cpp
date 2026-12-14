// Enumerate maximal classes. Optimize a fractional coverage bound with a
// simplex tableau over sign prices, then round and recompute using integers.
#include <vector>
#include <cstdio>
#include <algorithm>
#include <ctime>
#include <cmath>
#include <cstdint>
using namespace std;
using B=__uint128_t;
inline int lo(B x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
inline int sz(B x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
constexpr int N=84,unit=100000;
struct Group{B mask;int cost;};
B ok[2][N],full;
vector<Group> v[2];
int n,w[N],price[2],sumw;
long long visits=0;
double cap;
clock_t epoch;
double seconds(){return double(clock()-epoch)/CLOCKS_PER_SEC;}

void enumerate(int t,B p,B x,B take){
    if(!p){
        if(!x)v[t].push_back({take,0});
        return;
    }
    int u=lo(p|x);
    for(B a=p&~ok[t][u];a;a&=a-1){
        int i=lo(a);
        enumerate(t,p&ok[t][i],x&ok[t][i],take|(B(1)<<i));
        p^=B(1)<<i;x|=B(1)<<i;
    }
}

int weight(B m){
    int z=0;
    for(;m;m&=m-1)z+=w[lo(m)];
    return z;
}
void prices(){
    int m=n+v[0].size()+v[1].size();
    int d=n+2;
    vector<vector<double>> tab(m+1,vector<double>(d+1,0));
    vector<int> basic(m),freevar(d);
    for(int j=0;j<d;j++)freevar[j]=j;
    for(int i=0;i<m;i++)basic[i]=i+d;
    for(int i=0;i<n;++i){
        tab[i][i]=tab[i][d]=1;
        tab[m][i]=-1;
    }
    int a=n;
    for(int t=0;t<2;t++){
        tab[m][n+t]=2;
        for(auto g:v[t]){
            for(B b=g.mask;b;b&=b-1)tab[a][lo(b)]=1;
            tab[a++][n+t]=-1;
        }
    }
    for(int it=0;it<9000 && seconds()<cap*.4;it++){
        int j=min_element(tab[m].begin(),tab[m].begin()+d)-tab[m].begin();
        if(tab[m][j]>-1e-8)break;
        int r=-1;
        double best=1e20;
        for(int i=0;i<m;i++)if(tab[i][j]>1e-8){
            double ratio=tab[i][d]/tab[i][j];
            if(ratio<best-1e-8 || (abs(ratio-best)<1e-8 && tab[i][j]>tab[r][j])){
                best=ratio;r=i;
            }
        }
        if(r<0)break;
        double inv=1/tab[r][j];
        tab[r][j]=1;
        for(int k=0;k<=d;k++)tab[r][k]*=inv;
        for(int i=0;i<=m;i++)if(i!=r && abs(tab[i][j])>1e-11){
            double x=tab[i][j];
            tab[i][j]=0;
            for(int k=0;k<=d;k++)tab[i][k]-=x*tab[r][k];
        }
        swap(basic[r],freevar[j]);
    }
    for(int i=0;i<m;i++)if(basic[i]<n)w[basic[i]]=int(round(unit*clamp(tab[i][d],0.,1.)));
    sumw=weight(full);
    for(int t=0;t<2;t++){
        for(auto &g:v[t]){
            g.cost=weight(g.mask);
            price[t]=max(price[t],g.cost);
        }
        sort(v[t].begin(),v[t].end(),[](Group a,Group b){return a.cost>b.cost;});
    }
}
int best=0;
B current[4],answer[4];
void improve(B cover){
    if(sz(cover)>best){
        best=sz(cover);
        copy(current,current+4,answer);
    }
}
void greedy(){
    for(int o=0;o<6;o++){
        int seq[6][4]={{0,1,2,3},{0,2,1,3},{0,2,3,1},{2,0,1,3},{2,0,3,1},{2,3,0,1}};
        for(int r=0;r<40;r++){
            fill(current,current+4,0);
            for(int k=0;k<12;k++){
                int j=seq[o][k%4];
                B covered=0;
                for(int l=0;l<4;l++)if(j!=l)covered|=current[l];
                int gain=-1;
                for(auto g:v[j/2]){
                    int z=sz(g.mask&~covered);
                    if(z>gain){gain=z;current[j]=g.mask;}
                }
                if(!k)current[j]=v[j/2][(r*131)%v[j/2].size()].mask;
                if(k>=3)improve(covered|current[j]);
            }
        }
    }
}
void coverSearch(int i,int start,B covered,int available){
    if((++visits&1023)==0 && seconds()>cap)throw 1;
    if(available<(best+1)*unit)return;
    if(i==4){improve(covered);return;}
    int t=i/2;
    int next=available-price[t];
    for(int j=start;j<int(v[t].size());j++){
        auto g=v[t][j];
        if(next+g.cost<(best+1)*unit)break;
        int upper=next+g.cost-weight(g.mask&covered);
        if(upper>=(best+1)*unit)coverSearch(i+1,i%2?0:j,covered|g.mask,upper);
    }
}
int main(){
    if(scanf("%d%lf",&n,&cap)!=2||n>N)return 1;
    epoch=clock();
    full=(B(1)<<n)-1;
    for(int i=0;i<n;++i){
        char row[N+1];
        if(scanf("%84s",row)!=1)return 1;
        for(int j=0;j<n;++j)if(i!=j)
            for(int t=0;t<2;t++)if(!((row[j]-48)&(1<<t)))ok[t][i]|=B(1)<<j;
    }
    for(int t=0;t<2;t++)enumerate(t,full,0,0);
    prices();
    int upper=n*unit-sumw+2*(price[0]+price[1]);
    greedy();
    fprintf(stderr,"groups %zu %zu bound %.6f best %d seconds %.3f\n",v[0].size(),v[1].size(),double(upper)/unit,best,seconds());
    int complete=1;
    try{coverSearch(0,0,0,upper);}catch(int){complete=0;}
    printf("%d %lld %.6f",complete,visits,seconds());
    B unseen=full;
    for(int d=0;d<4;d++){
        for(B m=answer[d]&unseen;m;m&=m-1)printf(" %d",d*n+lo(m));
        unseen&=~answer[d];
    }
    puts("");
    printf("%zu %zu %d %d %d",v[0].size(),v[1].size(),upper,price[0],price[1]);
    for(int i=0;i<n;++i)printf(" %d",w[i]);
    puts("");
}
