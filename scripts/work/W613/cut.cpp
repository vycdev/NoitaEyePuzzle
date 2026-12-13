// Minimum number of monochrome triples. Objective in eighths.
// Contract a pair of signs with fixed product, keeping the diagonal in C.
// Floating point proposes bounds. Only integer elimination prunes branches.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <ctime>
#include <iostream>
#include <random>
#include <vector>
#include <array>
using namespace std;
constexpr int N=84,K=8;
using Vec=array<double,K>;
using Row=array<int,N>;
using ll=long long;
constexpr ll scale=1000000;
mt19937 gen(613);
double dot(const Vec &a,const Vec &b) {
    double r=0; for(int j=0;j<K;j++) r+=a[j]*b[j]; return r;
}
double unit(Vec &a) {
    double r=sqrt(dot(a,a));
    if(r>1e-14) for(auto &x:a)x/=r;
    else a[0]=1;
    return r;
}
bool trace=false;
int n0,inc,balanced,bound,penalty;
long long nodes,prunes;
double until;
Row win,bal;
struct Problem {
    int n,C;
    Row A[N],rep;
    Vec v[N];
    void contract(int a,int b,int z) {
        assert(a<b);
        C+=2*z*A[a][b];
        for(int i=0;i<n;i++) if(i!=a && i!=b) A[i][a]=A[a][i]+=z*A[b][i];
        for(int i=0;i<n0;i++){
            int t=rep[i],u=abs(t)-1;
            if(u==b) rep[i]=(t<0?-1:1)*z*(a+1);
            else if(u==n-1) rep[i]=(t<0?-1:1)*(b+1);
        }
        --n;
        if(b!=n) {
            v[b]=v[n];
            for(int i=0;i<n;i++) A[b][i]=A[i][b]=A[n][i];
            A[b][b]=0;
        }
    }
    void candidate(Row x) {
        Row g{};
        for(int i=0;i<n;i++)for(int j=0;j<n;j++)g[i]+=A[i][j]*x[j];
        while(true){
            int best=0,k=-1;
            for(int i=0;i<n;i++) if(x[i]*g[i]>best) {k=i;best=x[i]*g[i];}
            if(k<0)break;
            x[k]*=-1;
            for(int j=0;j<n;j++)g[j]+=2*A[k][j]*x[k];
        }
        int val=C,count=0;
        for(int i=0;i<n;i++)val+=x[i]*g[i];
        assert(val%8==0);
        Row w;
        for(int i=0;i<n0;i++){
            w[i]=x[abs(rep[i])-1]*(rep[i]<0?-1:1);
            count+=w[i];
        }
        int raw=val/8-penalty*(count*count-(n0%2))/8;
        if(abs(count)<=1 && raw<balanced) {balanced=raw;bal=w;}
        if(val/8<inc){inc=val/8;win=w;}
    }
    // Prove A + diag(d) positive definite. At every Schur step,
    // round each quotient down with error <1. Subtract the block
    // dimension from each remaining diagonal to dominate that error.
    bool cert(const ll *d) const {
        ll h[N][N];
        for(int i=0;i<n;i++){
            for(int j=i+1;j<n;j++) h[i][j]=scale*A[i][j];
            h[i][i]=d[i];
        }
        for(int k=0;k<n;k++){
            ll p=h[k][k]; if(p<=0 || p>10000000000LL)return false;
            for(int i=k+1;i<n;i++){
                if(abs(h[k][i])>3000000000LL)return false;
            }
            for(int i=k+1;i<n;i++){
                h[i][i]-=n-k-1;
                for(int j=i;j<n;j++){
                    // Truncation toward zero also has absolute error <1.
                    ll q=h[k][i]*h[k][j]/p;
                    if(abs(q)>10000000000LL)return false;
                    h[i][j]-=q;
                }
            }
        }
        return true;
    }
    bool prove(int target,const double *d,double sum,bool print=false) const {
        ll budget=ll(C-8*target)*scale;
        if(sum*scale>budget) return false;
        ll w[N],total=0;
        for(int i=0;i<n;i++){
            w[i]=llround(scale*d[i]+(budget-sum*scale)/n)-1;
            total+=w[i];
        }
        if(total>budget || !cert(w))return false;
        if(print){
            cout<<"dual "<<target;
            for(int i=0;i<n;i++)cout<<" "<<w[i];
            cout<<"\n"<<flush;
        }
        return true;
    }
    bool solve(int depth){
        ++nodes;
        if(nodes%128==0 && double(clock())/CLOCKS_PER_SEC>=until)return false;
        if(n==1){if(trace)cerr<<"L\n";candidate(Row{1});return true;}
        double d[N]={},sum=0;
        for(int sweep=0;sweep<(depth?36:240);sweep++){
            sum=0;
            for(int i=0;i<n;i++){
                Vec g{};
                for(int j=0;j<n;j++) if(A[i][j])
                    for(int t=0;t<K;t++) g[t]-=A[i][j]*v[j][t];
                sum+=d[i]=unit(g); v[i]=g;
            }
            if(sweep==3 || (!depth && sweep==239)){
                for(int z=0;z<(depth?1:512);z++){
                    Vec direction;
                    for(double &u:direction)u=double(int(gen()))/2147483648.;
                    Row x;
                    for(int i=0;i<n;i++)x[i]=dot(v[i],direction)>0?1:-1;
                    candidate(x);
                }
            }
            if(depth && (sweep==5||sweep==15||sweep==35) && prove(inc-1,d,sum)){
                if(trace){
                    // Give each current coordinate a diagonal, in current order.
                    ll budget=ll(C-8*(inc-1))*scale;
                    cerr<<"D";
                    for(int i=0;i<n;++i)cerr<<" "<<llround(scale*d[i]+(budget-sum*scale)/n)-1;
                    cerr<<"\n";
                }
                ++prunes;return true;
            }
        }
        if(!depth){
            for(int t=int(floor((C-sum)/8));;--t) if(prove(t,d,sum,true)){bound=t+1;break;}
            cout<<"initial "<<bound<<" "<<inc<<" "<<balanced<<"\n"<<flush;
            if(bound>=inc)return true;
        }
        int a=0,b=1; double best=-1;
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
            double corr=abs(dot(v[i],v[j]));
            double score=(d[i]+d[j]+2*abs(A[i][j]))*(1.1-corr);
            if(score>best){a=i;b=j;best=score;}
        }
        int sign=dot(v[a],v[b])>0?1:-1;
        if(trace)cerr<<"B "<<a<<" "<<b<<" "<<sign<<"\n";
        for(int z:{sign,-sign}){
            Problem q=*this;
            q.contract(a,b,z);
            if(!q.solve(depth+1))return false;
        }
        return true;
    }
};
int main(int argc,char**){
    trace=argc>1; cerr.tie(nullptr); cerr.unsetf(ios::unitbuf);
    int m,sec;
    while(cin>>n0>>m>>sec>>penalty){
        Problem p{}; p.n=n0; p.C=2*m+penalty*(n0-n0%2);
        for(int k=0;k<m;k++){
            int r[3];cin>>r[0]>>r[1]>>r[2];
            for(int i=0;i<3;i++){
                int a=r[i],b=r[(i+1)%3];
                if(a==b)p.C+=2;
                else {++p.A[a][b];++p.A[b][a];}
            }
        }
        for(int i=0;i<n0;i++){
            p.rep[i]=i+1;
            for(int j=0;j<n0;j++)if(i!=j)p.A[i][j]+=penalty;
            for(auto &u:p.v[i])u=double(int(gen()))/2147483648.;
            unit(p.v[i]);
        }
        inc=balanced=100000000;nodes=prunes=0;
        double start=double(clock())/CLOCKS_PER_SEC;
        until=start+sec;
        bool ok=p.solve(0);
        cout<<"final "<<ok<<" "<<inc<<" "<<balanced<<" "<<nodes<<" "<<prunes<<" "<<double(clock())/CLOCKS_PER_SEC-start<<" ";
        for(int i=0;i<n0;i++)cout<<(win[i]>0);
        cout<<" ";
        for(int i=0;i<n0;i++)cout<<(bal[i]>0);
        cout<<endl;
    }
}
