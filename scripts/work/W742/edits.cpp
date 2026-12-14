// Necessary rank ownership with two edits per side. A shift may jump by
// at most one. At an edit clock and its successor we impose no condition.
#include <cstdint>
#include <ctime>
#include <algorithm>
using namespace std;
using B=unsigned char;
using U=uint64_t;
struct Test {
    const B *s;
    int n,m,T,turn[64];
    int who[82]={},stamp[82]={},tag=0;
    int *out,limit,count=0;
    U probes=0,checks=0;
    bool put(int t,int shift){
        int i=t+shift;
        if(i>=m||(t&&i==0))return false;
        int b=turn[t]+(t?s[i-1]:0);
        if(b>=n)b-=n;
        if(stamp[b]==tag)return who[b]==s[i];
        stamp[b]=tag;who[b]=s[i];
        return true;
    }
    void save(int j,int a,int b,int g,int h){
        if(count<limit){
            out[count*5]=j;out[count*5+1]=a;out[count*5+2]=b;
            out[count*5+3]=g;out[count*5+4]=h;
        }
        count++;
    }
    void forward(int j){
        // a <= first bad prefix t. b >= last bad suffix t minus one.
        int P=0;
        ++tag;while(P<T&&put(P,0))P++;
        P=min(P,T-1);
        for(int h=-2;h<=2;h++){
            int t=T-1;
            ++tag;while(t>=2&&put(t,h))--t;
            int Q=max(0,t-1);
            for(int g=max(-1,h-1);g<=min(1,h+1);g++){
                // [P+2,Q) must be present in every possible middle.
                ++tag;
                int u=P+2;
                while(u<Q&&put(u,g))u++;
                if(u<Q)continue;
                for(int a=0;a<=P;a++){
                    ++probes;
                    ++tag;
                    for(int i=0;i<a;i++)put(i,0);
                    int b=max(a,Q);
                    int i=a+2;
                    while(i<b&&put(i,g))i++;
                    if(i<b)continue;
                    for(;b<T;b++){
                        ++checks;
                        // Test suffix against earlier entries, without
                        // changing the current prefix + middle.
                        bool ok=true;
                        for(int v=T-1;v>=b+2;--v){
                            int z=v+h;
                            int site=(turn[v]+s[z-1])%n;
                            if(stamp[site]==tag&&who[site]!=s[z]){ok=false;break;}
                        }
                        if(ok)save(j,a,b,g,h);
                        if(b>=a+2&&!put(b,g))break;
                    }
                }
            }
        }
    }
    // Independent route: reverse search with a two-word footprint.
    // For a fixed b first insert the whole suffix, then grow the middle
    // leftwards as a decreases and test prefix compatibility.
    U used[2];
    bool add(int t,int shift,bool read=false){
        int i=t+shift;
        if(i>=m||(t&&i<1))return false;
        int b=((t?s[i-1]:0)+turn[t])%n;
        U bit=U(1)<<(b&63);
        if(used[b>>6]&bit)return who[b]==s[i];
        if(!read){who[b]=s[i];used[b>>6]|=bit;}
        return true;
    }
    void backward(int j){
        int p=0;used[0]=used[1]=0;
        while(p<T-1&&add(p,0))p++;
        for(int h=2;h>=-2;h--){
            used[0]=used[1]=0;
            int q=T-1;
            while(q>=2&&add(q,h))q--;
            for(int g=1;g>=-1;g--){
                if(h-g>1||g-h>1)continue;
                used[0]=used[1]=0;
                int l=q-2;
                while(l>p+1&&add(l,g))l--;
                if(l>p+1)continue;
                for(int b=T-1;b>=max(0,q-1);b--){
                    ++probes;
                    used[0]=used[1]=0;
                    for(int i=b+2;i<T;i++)add(i,h);
                    int stop=b-1;
                    for(int a=min(p,b);a>=0;a--){
                        bool pass=true;
                        while(stop>a+1){
                            if(!add(stop,g)){pass=false;break;}
                            --stop;
                        }
                        if(!pass)break;
                        checks++;
                        for(int t=0;t<a;t++)if(!add(t,0,true)){pass=false;break;}
                        if(pass)save(j,a,b,g,h);
                    }
                }
            }
        }
    }
};
extern "C" int edits(int n,int T,const B *src,int length,const int *starts,int num,
                     const B *key,const B *y,int alt,int cap,int *out,U *stats,double seconds){
    Test x{};
    x.n=n;x.T=T;x.out=out;x.limit=cap;
    for(int i=0;i<T;i++)x.turn[i]=(key[i]+y[i])%n;
    auto t=clock();
    for(int j=0;j<num;j++){
        if((j&1023)==0&&(clock()-t)>seconds*CLOCKS_PER_SEC)return -1;
        x.s=src+starts[j];x.m=length-starts[j];
        if(alt)x.backward(starts[j]);
        else x.forward(starts[j]);
        if(x.count>cap)return -2;
    }
    stats[0]=x.probes;stats[1]=x.checks;
    return x.count;
}
