// Rectangle tests. Input is a list of packets followed by (subset, horizon).
// Try every fixed coefficient until one is feasible. A uses raw interval
// masks and prefix sums, B accumulates translated differences characterwise.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>

using namespace std;
using Bits=unsigned __int128;
using Pos=array<int,9>;
constexpr int M=82, LEN=140;
constexpr Bits ALL=(Bits(1)<<M)-1;
constexpr int LIMIT=2000000;
Bits bit[M];
int weight(Bits x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
double elapsed(){return double(clock())/CLOCKS_PER_SEC;}

struct Body {
    int len, z[LEN], sum[LEN+1], next[LEN+1][M];
    Bits interval[LEN][LEN+1];
    void init(){
        sum[0]=0;
        for(int j=0;j<len;j++){
            sum[j+1]=sum[j]+z[j];
            interval[j][j]=0;
            for(int k=j;k<len;k++) interval[j][k+1]=interval[j][k]|bit[z[k]];
        }
        fill_n(next[len],M,len);
        for(int j=len-1;j>=0;j--){
            copy_n(next[j+1],M,next[j]);
            next[j][z[j]]=j;
        }
    }
};

struct Cap{};
struct Test {
    const Body *rows;
    int mask, a, branches=0, depth=0;
    Pos end;
    double deadline;
    void tick(int w) {
        if(++branches>LIMIT || (branches%16384==0 && elapsed()>=deadline)) throw Cap{};
        depth=max(depth,w);
    }
    bool visit(const Pos &at,const Pos &h,int w) {
        if(at==end) return true;
        for(int d=0;d<M;d++){
            tick(w);
            Pos to=at, newH={};
            Bits used=0;
            bool ok=true;
            for(int live=mask;live;live&=live-1){
                int i=__builtin_ctz(live);
                const Body &row=rows[i];
                int p=at[i];
                if(p>=end[i]) continue;
                int b=(d+a*h[i])%M;
                int j=min(end[i],row.next[p][b]);
                Bits u=row.interval[p][j];
                used|=(u>>b)|((u<<(M-b))&ALL);
                if(weight(used)>36){ok=false;break;}
                newH[i]=(row.sum[j]-row.sum[p]+(j-p)*(M-b))%M;
                to[i]=min(j+1,end[i]);
            }
            if(ok && visit(to,newH,w+1)) return true;
        }
        return false;
    }
    bool replay(const Pos &at,const Pos &offset,int w) {
        if(at==end) return true;
        // Inline sorting of panels is unnecessary. Use reverse panel order.
        for(int d=0;d<M;d++){
            tick(w);
            Pos to=at, change={};
            Bits used=0;
            int k=0;
            for(int i=8;i>=0 && k<=36;--i){
                int extra=0;
                int c=(d+offset[i])%M;
                while(to[i]<end[i]){
                    int x=(rows[i].z[to[i]++]+M-c)%M;
                    if(x==0) break;
                    extra+=x;
                    if(!(used&bit[x])){
                        used|=bit[x];
                        if(++k>36) break;
                    }
                }
                change[i]=(extra*a)%M;
            }
            if(k<=36 && replay(to,change,w+1)) return true;
        }
        return false;
    }
};

int main(int argc,char **argv){
    assert(argc==3);
    int r=stoi(argv[1]);
    double deadline=stod(argv[2]);
    for(int x=0;x<M;x++) bit[x]=Bits(1)<<x;
    int n; cin>>n;
    vector<array<Body,9>> pk(n);
    for(auto &packet:pk) for(Body &row:packet) {
        cin>>row.len; assert(row.len<=LEN);
        for(int j=0;j<row.len;j++){cin>>row.z[j]; assert(0<=row.z[j] && row.z[j]<M);}
        if(!r) row.init();
    }
    int subset,horizon,lo,hi,first,last;
    while(cin>>subset>>horizon>>lo>>hi>>first>>last){
        // 0 all impossible, 1 compatible, 2 branch cap, 3 CPU cap.
        int status=0, finish=-1, cells=0, deepest=0, most=0;
        long long total=0;
        for(int i=lo;i<hi && status==0;i++) for(int a=first;a<last;a++){
            if(elapsed()>=deadline){status=3;break;}
            Test test;
            test.rows=pk[i].data(); test.mask=subset;
            test.a=a; test.deadline=deadline;
            for(int k=0;k<9;k++)
                test.end[k]=(subset>>k&1)?min(test.rows[k].len,horizon):0;
            try {
                status=r?test.replay({},{},0):test.visit({},{},0);
            } catch(Cap&) {status=elapsed()>=deadline?3:2;}
            cells++;
            deepest=max(deepest,test.depth);
            most=max(most,min(test.branches,LIMIT));
            total+=min(test.branches,LIMIT);
            if(status){finish=i*M+a;break;}
        }
        cout<<status<<" "<<finish<<" "<<cells<<" "<<total<<" "<<deepest<<" "<<most<<" "<<elapsed()<<endl;
        if(status==3) break;
    }
}
