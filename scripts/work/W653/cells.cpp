// Column generation for minimizing the total installed cells. Price every
// homogeneous class by its maximum overlap. Singleton columns are present.
#include <vector>
#include <array>
#include <set>
#include <algorithm>
#include <cstdio>
#include <cmath>
#include <ctime>
#include <cstdint>
using namespace std;
using B=__uint128_t;
inline int lo(B x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
inline int sz(B x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
constexpr int N=84;
int n;
B full,blocked[2][N];
vector<B> cuts;
struct Col{B m;int t,c;};
vector<Col> pool;
set<B> known;
double w[N],lambda_;
bool lanes;
clock_t start_;
double elapsed(){return double(clock()-start_)/CLOCKS_PER_SEC;}

int cost(B mask){
    int d=0;
    for(B cut:cuts)d=max(d,sz(cut&mask));
    return d;
}
void add(B m,int t){
    if(known.insert(m).second)pool.push_back({m,t,cost(m)});
}
vector<pair<int,double>> primal;
void simplex(){
    int rows=pool.size();
    int d=n+int(lanes);
    vector<array<double,N+1>> a(rows+1);
    vector<int> basic(rows),free_(d);
    for(int j=0;j<d;j++){
        free_[j]=j;
        a[rows][j]=-1;
    }
    for(int i=0;i<rows;i++){
        basic[i]=d+i;
        a[i][d]=pool[i].c;
        if(lanes){
            a[i][d]=1.;
            a[i][n]=-pool[i].c;
            a[rows][n]=30;
        }
        for(B m=pool[i].m;m;m&=m-1)a[i][lo(m)]=1.;
    }
    for(int steps=0;;steps++){
        if(steps>10000 || elapsed()>598)throw 1;
        int j=min_element(a[rows].begin(),a[rows].begin()+d)-a[rows].begin();
        if(a[rows][j]>-1e-8)break;
        int r=-1;
        double best=1e20;
        for(int i=0;i<rows;i++)if(a[i][j]>1e-8){
            double z=a[i][d]/a[i][j];
            if(z<best-1e-8 || (abs(z-best)<1e-8 && a[i][j]>a[r][j])){best=z;r=i;}
        }
        if(r<0)throw 1;
        double inv=1/a[r][j];
        a[r][j]=1;
        for(int k=0;k<=d;k++)a[r][k]*=inv;
        for(int i=0;i<=rows;i++)if(i!=r && abs(a[i][j])>1e-11){
            double u=a[i][j];
            a[i][j]=0;
            for(int k=0;k<=d;k++)a[i][k]-=u*a[r][k];
        }
        swap(basic[r],free_[j]);
    }
    fill(w,w+n,0.);
    for(int i=0;i<rows;i++)if(basic[i]<n)w[basic[i]]=max(0.,a[i][d]);
    lambda_=0;
    for(int i=0;i<rows;i++)if(lanes && basic[i]==n)lambda_=max(0.,a[i][d]);
    primal.clear();
    for(int i=0;i<d;++i)if(free_[i]>=d && a[rows][i]>1e-7)
        primal.push_back({free_[i]-d,a[rows][i]});
}
struct Violation{double gap=0;B group=0;int t=0;};
Violation best[N];
long long visited;
void price(int t,B chosen,B p,double sum){
    if((++visited&65535)==0 && elapsed()>598)throw 1;
    if(sum>1.0000001){
        double gap=sum-(lanes?1+lambda_*cost(chosen):cost(chosen));
        if(gap>1e-7)
            for(B m=chosen;m;m&=m-1){
                int j=lo(m);
                if(gap>best[j].gap)best[j]={gap,chosen,t};
            }
    }
    while(p){
        int j=lo(p);p&=p-1;
        price(t,chosen|(B(1)<<j),p&~blocked[t][j],sum+w[j]);
    }
}
void printmask(B m){
    for(int i=0;i<n;i++)putchar('0'+int(m>>i&1));
}
int main(int argc,char**){
    lanes=argc>1;
    int nc;
    if(scanf("%d%d",&n,&nc)!=2 || n>N)return 1;
    start_=clock();
    full=(B(1)<<n)-1;
    for(int i=0;i<n+nc;i++){
        char r[N+1];
        if(scanf("%84s",r)!=1)return 1;
        B cut=0;
        for(int j=0;j<n;j++){
            if(i>=n){if(r[j]=='1')cut|=B(1)<<j;}
            else for(int t=0;t<2;t++)if((r[j]-48)&(1<<t))blocked[t][i]|=B(1)<<j;
        }
        if(i>=n)cuts.push_back(cut);
    }
    for(int i=0;i<n;i++)add(B(1)<<i,0);
    for(int t=0;t<2;t++)
        for(int i=0;i<n;i++)for(int j=0;j<i;j++)
            if(!(blocked[t][i]>>j&1))add((B(1)<<i)|(B(1)<<j),t);
    if(lanes){
        int count;
        if(scanf("%d",&count)!=1)return 1;
        for(int i=0;i<count;i++){
            int t;
            char r[N+1];
            if(scanf("%d%84s",&t,r)!=2)return 1;
            B m=0;
            for(int j=0;j<n;j++)if(r[j]=='1')m|=B(1)<<j;
            add(m,t);
        }
    }
    try{
        for(int it=0;it<200;it++){
            simplex();
            B supp=0;
            double sum=0;
            for(int i=0;i<n;i++){
                best[i]={};
                sum+=w[i];if(w[i]>1e-7)supp|=B(1)<<i;
            }
            visited=0;
            for(int t=0;t<2;t++)price(t,0,supp,0.);
            int z=pool.size();
            for(int i=0;i<n;i++)if(best[i].group)add(best[i].group,best[i].t);
            fprintf(stderr,"%d %d support %d lp %.7f +%d time %.4f\n",it,z,sz(supp),sum-30*lambda_,int(pool.size())-z,elapsed());
            if(int(pool.size())==z)break;
        }
    }catch(int){return 1;}
    printf("%.6f %lld\n",elapsed(),visited);
    if(lanes)printf("%.12f ",lambda_);
    for(int j=0;j<n;j++)printf("%.12f ",w[j]);
    puts("");
    for(auto p:primal){
        Col c=pool[p.first];
        printf("%d %d %.10f ",c.t,c.c,p.second);printmask(c.m);puts("");
    }
}
