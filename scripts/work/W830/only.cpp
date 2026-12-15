// Follow-up 6. Literal gathers through complete words only.
#include <cstdint>
#include <array>
#include <algorithm>
#include <ctime>
#include <cassert>
using namespace std;
namespace only {
using U=unsigned char;
using Deck=array<U,83>;
struct Timeout {};
struct Test {
    int a,n,d,e,N;
    Deck b{},g[257]{};
    const U *q,*wire[2],*text[2];
    int last[2]{},step[30]{};
    U *out;
    uint64_t nodes=0;
    double end;
    bool stop;
    Test(int n,int a,const U *deck,const U *s,const U *q,int d,int e,int N,double left):
      a(a),n(n),d(d),e(e),N(N),q(q),end(double(clock())/CLOCKS_PER_SEC+left) {
        copy_n(deck,n,b.data());
        for(int j=0;j<n;j++) g[128][j]=j;
        for(int k=1;k<=128;k++) for(int j=0;j<n;j++){
            g[128+k][j]=s[g[127+k][j]];
            g[128-k][s[j]]=g[129-k][j];
        }
    }
    void read(int h,const U *t,const U *w){
        wire[h]=w;text[h]=t;
        last[h]=N-1;
        if(t) while(last[h]>=0 && t[last[h]]!=a-1) --last[h];
    }
    bool done(int h,int r) {
        if(!h && text[1]) return permanent(1,0,r,0,b);
        if(r<0) fill_n(out,n,1); else out[r]=1;
        return stop;
    }
    bool permanent(int h,int i,int r,int sum,const Deck &deck){
        if(((++nodes)&65535)==0 && double(clock())/CLOCKS_PER_SEC>end) throw Timeout{};
        if(i>last[h]) return done(h,r);
        int x=text[h][i];
        if(x==a-1) {
            auto &p=g[128+sum];
            auto target=wire[h][i];
            if(r<0) {
                r=0;
                while(deck[p[r]]!=target) ++r;
            } else if(deck[p[r]]!=target) return false;
            if(i==last[h]) return done(h,r);
            Deck next{};
            for(int j=0;j<n;j++) next[j]=deck[p[q[j]]];
            return permanent(h,i+1,r,0,next);
        }
        if(step[x]) return permanent(h,i+1,r,sum+step[x],deck);
        for(int k:{d,e}){
            step[x]=k;
            if(permanent(h,i+1,r,sum+k,deck)){step[x]=0;return true;}
        }
        step[x]=0;
        return false;
    }
    bool relaxed(int i,int r,const Deck &deck){
        if(((++nodes)&65535)==0 && double(clock())/CLOCKS_PER_SEC>end) throw Timeout{};
        if(i>last[0]) return done(0,r);
        int j=i;
        while(text[0][j]!=a-1) ++j;
        for(int count=0;count<=j-i;count++){
            auto &p=g[128+(j-i-count)*d+count*e];
            int x=r;
            auto target=wire[0][j];
            if(x<0){
                x=0;
                while(deck[p[x]]!=target) ++x;
            } else if(deck[p[x]]!=target) continue;
            if(j==last[0]){
                if(done(0,x)) return true;
            } else {
                Deck next{};
                for(int l=0;l<n;++l) next[l]=deck[p[q[l]]];
                if(relaxed(j+1,x,next)) return true;
            }
        }
        return false;
    }
};
}
extern "C" int spaces_b(const unsigned char *b,const unsigned char *s,const unsigned char *q,
                        int n,int a,int d,int e,const unsigned char *book,const int *starts,int size,
                        const unsigned char *w,int N,int mode,const unsigned char *t2,const unsigned char *w2,
                        unsigned char *out,double left){
    only::Test test(n,a,b,s,q,d,e,N,left);
    test.read(1,t2,w2);
    test.stop=(mode==0 || mode==3);
    try {
        for(int j=0;j<size;j++){
            test.read(0,book+starts[j],w);
            test.out=test.stop?test.b.data():out;
            unsigned char one[83]{};
            if(test.stop) test.out=one;
            bool ok=mode<2?test.relaxed(0,-1,test.b):test.permanent(0,0,-1,0,test.b);
            if(test.stop) out[j]=ok;
        }
    } catch (only::Timeout &) {return 1;}
    return 0;
}
