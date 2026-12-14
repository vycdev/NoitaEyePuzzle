// Exact finite-domain CP. Turn variables own entire rows. Pool size domains are
// projected after each row. At a complete turn assignment, partition the sites
// by exhaustive rooted subset choices and check the requested copy ranks.
#include <cstdio>
#include <cassert>
#include <algorithm>
#include <vector>
#include <array>
#include <numeric>
#include <ctime>
#include <cstdint>
using namespace std;
using U=uint64_t;
const int P=2147483647;
const int SCALE=1000000;
int n,A,M,N,R,mode,arg,depthmax;
struct Visit{int g,y,s;U unary;int o[64];};
vector<Visit> dataV;
vector<vector<int>> rows,placed;
vector<int> order,choice,book,truth;
vector<U> sizes,compat;
int turn[83];
long long branches,cutq,cutsize,leaves,cover;
bool cap;
double stopat;
bool late(){return cap || (cap=(double(clock())/CLOCKS_PER_SEC>=stopat));}
int price(U m){return SCALE/(64-__builtin_clzll(m));}
U bit(int i){return U(1)<<(i-1);}
void init(){
    for(auto &v:dataV){
        v.unary=0;
        for(int m=1;m<=M;m++){
            int o=(R?((m-1LL)*v.s+P/2):1LL*m*v.s)/P;
            v.o[m]=o;
            if(o<=v.y && m-1-o<=n-1-v.y)v.unary|=bit(m);
        }
    }
    compat.assign(N*N,0);
    for(int i=0;i<N;i++)for(int j=0;j<i;j++){
        Visit &x=dataV[i],&y=dataV[j];
        Visit &l=x.y<y.y?x:y,&h=x.y<y.y?y:x;
        U ok=1;
        if(!(4LL*l.s>3LL*P && 4LL*h.s<P) && !(x.y==y.y && 4LL*h.s>3LL*P && 4LL*l.s<P)){
            for(int m=2;m<=M;m++)if(l.o[m]<=h.o[m] && h.o[m]-l.o[m]<=h.y-l.y)ok|=bit(m);
        }
        compat[i*N+j]=compat[j*N+i]=ok;
    }
    order.clear();
    for(int i=0;i<=n;i++)if(!rows[i].empty())order.push_back(i);
    stable_sort(order.begin(),order.end(),[](int g,int h){return rows[g].size()>rows[h].size();});
}
bool partition(int k,int left);
bool grow(int k,int left,int next,int rem,int m){
    if(((++cover)&2047)==0 && late())return false;
    if(!rem){
        for(int b=0;b<n;b++)if(book[b]==k)for(int j:placed[b]){
            auto &v=dataV[j];
            int o=0;
            for(int r=1;r<=v.y;r++)o+=book[(b+n-r)%n]==k;
            if(o!=v.o[m])return false;
        }
        return partition(k+1,left-m);
    }
    for(int c=next;c<=n-rem && !cap;c++)if(book[c]<0 && (sizes[c]&bit(m))){
        book[c]=k;
        if(grow(k,left,c+1,rem-1,m))return true;
        book[c]=-1;
    }
    return false;
}
bool partition(int k,int left){
    if(k==A)return !left;
    if(left<A-k)return false;
    int b=0;
    while(book[b]!=-1)b++;
    book[b]=k;
    for(int m=1;m<=min(M,left-(A-k-1)) && !cap;m++)if(sizes[b]&bit(m))
        if(grow(k,left,b+1,m-1,m))return true;
    book[b]=-1;
    return false;
}
// For an assigned row each endpoint sees one fixed y, possibly at multiple clocks.
struct Undo{int b;U old;};
bool search(int d,int cost,int ones){
    depthmax=max(depthmax,d);
    if(d==int(order.size())){
        leaves++;
        if(mode==1){ // supplied table and supplied partition
            book=truth;
            for(int b=0;b<n;b++){
                int m=count(book.begin(),book.end(),book[b]);
                if(m>M || !(sizes[b]&bit(m)))return false;
                for(int j:placed[b]){
                    auto &v=dataV[j]; int o=0;
                    for(int i=1;i<=v.y;i++)o+=book[(b+n-i)%n]==book[b];
                    if(o!=v.o[m])return false;
                }
            }
            return true;
        }
        return partition(0,n);
    }
    int g=order[d];
    vector<pair<int,int>> trials;
    // In the unrestricted case rotate the book to make the first used turn zero.
    int K=mode==1?1:(mode==2?2:(d? n:1));
    for(int a0=0;a0<K && !cap;a0++){
        int a=mode==1?turn[g]:(mode==2?a0*arg:a0);
        if(((++branches)&1023)==0 && late())return false;
        int now=cost,singles=ones;
        vector<Undo> log;log.reserve(rows[g].size());
        for(int i:rows[g]){
            auto &v=dataV[i];
            int b=(a+v.y)%n;
            U old=sizes[b],mask=old&v.unary;
            if(mask!=1)for(int j:placed[b]){
                mask&=compat[i*N+j]; if(mask==1)break;
            }
            now+=price(mask)-price(old);
            singles+=(old!=1 && mask==1);
            log.push_back({b,old});sizes[b]=mask;placed[b].push_back(i);
            if(singles>=A && A<n){cutq++; break;}
            if(now>A*SCALE){cutsize++;break;}
        }
        if((singles<A || A==n) && now<=A*SCALE){
            turn[g]=a;
            if(search(d+1,now,singles))return true;
        }
        for(auto it=log.rbegin();it!=log.rend();it++){
            sizes[it->b]=it->old;placed[it->b].pop_back();
        }
    }
    return false;
}
int main(){
    double budget;
    int maxM;
    while(scanf("%d%d%d%d%d%d%lf%d",&n,&N,&R,&A,&mode,&arg,&budget,&maxM)==8){
        double start=double(clock())/CLOCKS_PER_SEC;
        stopat=start+budget;
        M=n-A+1;assert(M<=63 && M>=1 && n<=82 && maxM==M);
        rows.assign(n+1,{});placed.assign(n,{});sizes.assign(n,(U(1)<<M)-1);
        dataV.resize(N);book.assign(n,-1);truth.resize(n);
        fill(turn,turn+n+1,0);
        for(int i=0;i<N;i++){
            auto &v=dataV[i];int ok=scanf("%d%d%d",&v.g,&v.y,&v.s);assert(ok==3);
            rows[v.g].push_back(i);
        }
        if(mode==1){
            for(int i=0;i<=n;i++){int ok=scanf("%d",&turn[i]);assert(ok==1);}
            for(int &b:truth){int ok=scanf("%d",&b);assert(ok==1);}
        }
        init();
        depthmax=0;cap=false;branches=cutq=cutsize=leaves=cover=0;
        bool sat=search(0,n*price(sizes[0]),M==1?n:0);
        printf("%s %lld %lld %lld %lld %lld %d %.6f\n",sat?"SAT":cap?"UNKNOWN":"UNSAT",branches,cutq,cutsize,leaves,cover,depthmax,double(clock())/CLOCKS_PER_SEC-start);
        if(sat){
            for(int i=0;i<=n;i++)printf("%d ",turn[i]);
            for(int i:book)printf("%d ",i);
            puts("");
        }
        fflush(stdout);
    }
}
