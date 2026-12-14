// Check every 3-periodic and 2-progressive normalized marker stream.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <vector>
#include <ctime>
using namespace std;
using u8=uint8_t;
using Z=unsigned __int128;
constexpr int H=136,N=82;
static Z bit(int v){return Z(1)<<v;}
static int pop(Z z){return __builtin_popcountll(z)+__builtin_popcountll(z>>64);}

// All first-excess positions are one-based in the concatenated order.
// Return zero for feasibility. Values are unrestricted across words and
// panels only in the sense that their placement can be arbitrary but shared.
struct Event{
    int n,m,h,period,capacity;
    const u8 *lens,*y,*maps;
    u8 phase[H],upped[N][H];
    Z mask[2*N];
    void prepare(){
        for(int j=0;j<h;++j){
            phase[j]=j%period;
            for(int q=0;q<m;q++)
                upped[q][j]=(period==3?0:(q*(j/2))%m);
        }
        for(int r=0;r<2*m;r++) mask[r]=bit(r%m);
    }
    int check(int a,int c,int q){
        int shift[]={a,c,q};
        int pos=0,distinct=0;
        Z seen=1;
        for(int p=0;p<n;p++){
            int b=0;
            const auto row=y+p*h;
            for(int t=0;t<lens[p];t++){
                int j=t-b;
                int v=maps[b*m+row[t]]+m-shift[phase[j]]-upped[q][j];
                if(v<0) v+=m;
                Z u=mask[v];
                if(u==1) b=t+1;
                else if(!(seen&u)){
                    if(++distinct==capacity) return pos+t+1;
                    seen|=u;
                }
            }
            pos+=lens[p];
        }
        return 0;
    }
};

struct Segment{
    struct Row{
        Z prefix[H+1][3];
        u8 hit[3][N];
    };
    int n,m,h,period,capacity;
    const u8 *lens,*y,*maps;
    Z full;
    vector<Row> table;
    int pos[H][N],stamped[9]={},serial=0;
    void prepare(){
        full=bit(m)-1;
        table.resize(n*h);
        for(int b=0;b<h;b++)
            for(int z=0;z<m;z++) pos[b][maps[b*m+z]]=z;
    }
    void panel(int p,int q){
        int end=lens[p];
        for(int b=0;b<end;b++){
            Row &row=table[p*h+b];
            for(int i=0;i<period;i++){
                row.prefix[b][i]=0;
                fill(row.hit[i],row.hit[i]+m,end);
            }
            int i=0,extra=0;
            for(int t=b;t<end;t++){
                int v=(m+pos[b][y[p*h+t]]-extra)%m;
                if(row.hit[i][v]==end) row.hit[i][v]=t;
                for(int l=0;l<period;l++) row.prefix[t+1][l]=row.prefix[t][l];
                row.prefix[t+1][i]|=bit(v);
                if(++i==period){
                    i=0;
                    if(period==2) extra=(extra+q)%m;
                }
            }
        }
        stamped[p]=serial;
    }
    Z rotate(Z u,int d){return ((u>>d)|(u<<(m-d)))&full;}
    int check(int a,int c,int q){
        Z seen=0;
        int offset=0;
        for(int p=0;p<n;p++){
            if(stamped[p]!=serial) panel(p,q);
            for(int b=0;b<lens[p];){
                const Row &row=table[p*h+b];
                int t=min(row.hit[0][a],row.hit[1][c]);
                if(period==3) t=min(t,int(row.hit[2][q]));
                auto use=[&](int j){
                    Z z=seen|rotate(row.prefix[j][0],a)|rotate(row.prefix[j][1],c);
                    if(period==3) z|=rotate(row.prefix[j][2],q);
                    return z;
                };
                Z v=use(t);
                if(pop(v)>=capacity){
                    int lo=b,hi=t;
                    while(lo+1<hi){
                        int mid=(lo+hi)/2;
                        if(pop(use(mid))>=capacity) hi=mid; else lo=mid;
                    }
                    return offset+hi;
                }
                seen=v;
                b=t+1;
            }
            offset+=lens[p];
        }
        return 0;
    }
};

extern "C" int periods(int method,int m,int h,int n,const u8* length,const u8* y,
                       const u8* maps,int period,int cap,int* results,double seconds){
    assert(m<=N && h<=H && n<=9);
    clock_t start=clock();
    Segment s{};
    Event a{};
    a.n=s.n=n;a.m=s.m=m;a.h=s.h=h;a.period=s.period=period;
    a.lens=s.lens=length;a.y=s.y=y;a.maps=s.maps=maps;
    a.capacity=s.capacity=cap;
    if(method) s.prepare();else a.prepare();
    for(int q=0;q<m;q++){
        if(double(clock()-start)/CLOCKS_PER_SEC>=seconds) return 1;
        if(period==2 || q==0) ++s.serial;
        for(int u=0;u<m;u++) for(int v=0;v<m;v++)
            *results++=method?s.check(u,v,q):a.check(u,v,q);
    }
    return 0;
}
