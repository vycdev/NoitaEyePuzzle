// Second traversal. Rebuild printed lists, use inverse-action swapping,
// and enumerate every unordered column pair independently.
#include <cstdint>
#include <cassert>
#include <array>
#include <numeric>
#include <algorithm>
#include <vector>
#include <cstring>
using namespace std;
using byte_t=uint8_t;
using word=uint16_t;
using Map=array<byte_t,83>;
constexpr int M=160, MAX=83+4096+82*M;
static Map transitions[2][MAX];
static int ranges[15][5];
static Map id;
extern "C" int prepare(const byte_t *r) {
    for(auto &span:ranges) for(auto &x:span) x=*r++;
    iota(id.begin(),id.end(),0);
    // Schrage recurrence and nearest-integer rounding.
    int states[MAX+84],s=234899046;
    for(int &v:states){
        s=16807*(s%127773)-2836*(s/127773);
        if(s<0) s+=2147483647;
        v=s;
    }
    for(int w=82;w<=83;++w) for(int h=0;h<MAX;h++){
        Map &inv=transitions[w-82][h];
        inv=id;
        // Reversing the swaps takes each printed index back to the input.
        for(int i=1;i<w;i++){
            int j=int((int64_t(2*i)*states[h+w-i-1]+2147483647LL)/4294967294LL);
            swap(inv[i],inv[j]);
        }
    }
    return MAX;
}

// For each incompatible pair i<j, an aligned-letter error must hit [i,j].
// Disjoint intervals chosen greedily certify optimality, checked by DP.
static int split(const byte_t *a,const byte_t *b,int n,word *out,int r,word *pair_counts,
                 int *bounds=nullptr){
    int last=-1, opt=0, h=-1;
    int dp[161]={};
    for(int j=0;j<n;++j){
        int latest=-1;
        for(int i=0;i<j;++i) {
            if((a[i]==a[j])==(b[i]==b[j])) continue;
            int k=a[i]!=a[j];
            ++pair_counts[k];
            if(!out[2]) {out[2]=r+1;out[3]=j+1;out[4]=i+1;out[5]=k+1;}
            latest=i;
        }
        h=max(h,latest);
        dp[j+1]=h<0?0:1+dp[h];
        if(latest>last){
            if(bounds) {bounds[2*opt]=latest; bounds[2*opt+1]=j;}
            last=j; ++opt;
        }
        assert(dp[j+1]==opt);
    }
    return opt;
}
extern "C" int tiny(const byte_t *a,const byte_t *b,int n){
    word out[8]={};
    return split(a,b,n,out,0,out+6);
}
struct Block {int r,i,j;};
extern "C" int replay(int stop,int start,int w,int type,int base,int count,const byte_t *B,
                      const byte_t *len,const byte_t *g,word *check,word *scores){
    int off[9],N=0,maxlen=0;
    Map pos={},without[83];
    for(int i=0;i<83;i++){
        pos[B[i]]=i;
        int j=0;
        for(int k=0;k<83;k++) if(B[k]!=i) without[i][j++]=B[k];
    }
    byte_t rank[9*M],z[9*M];
    const int bar=start==1 ? B[0] : 5;
    for(int p=0;p<9;++p){
        off[p]=N;N+=len[p];maxlen=max(maxlen,int(len[p])-start);
        int prev=bar;
        for(int j=off[p]+start;j<N;j++){
            if(w==83) rank[j]=g[j];
            else {
                const auto &m=without[prev];
                int x=find(m.begin(),m.begin()+82,g[j])-m.begin();
                assert(x<82);
                rank[j]=x;
            }
            prev=g[j];
        }
    }
    for(int d=base;d<base+count;d++,check+=36,scores+=4){
        Map current=id,mask[M];
        for(int t=0;t<maxlen;t++){
            auto &q=transitions[w-82][stop+d+t*(w-1+(type>=6))];
            if(type>=4) {
                // In-place (R) swaps columns of the current list. C
                // permutes the entries. Work directly with the forward list.
                Map next=id;
                if(type==4 || type==5 || type>=10) {
                    for(int i=0;i<w;++i) next[q[i]]=current[i];
                } else if(type==6 || type==7) {
                    for(int i=0;i<w;++i) next[q[i]]=i;
                } else {
                    Map index=id;
                    for(int i=0;i<w;++i) index[current[i]]=i;
                    for(int i=0;i<w;++i) next[index[q[i]]]=i;
                }
                current=next;
                if(type%2) mask[t]=next;
                else for(int i=0;i<w;++i) mask[t][next[i]]=i;
            } else {
                Map next=id;
                for(int i=0;i<w;i++){
                    int x=type<2 ? q[i] : current[q[i]];
                    next[i]=x;
                    if(type%2) mask[t][x]=i;
                    else mask[t][i]=x;
                }
                current=next;
            }
        }
        fill_n(check,36,0);
        for(int p=8;p>=0;p--){
            int prev=bar;
            for(int t=0;t<len[p]-start;t++){
                int j=off[p]+start+t;
                int x=mask[t][rank[j]];
                z[j]=w==83 ? x : without[prev][x];
                if(z[j]==prev){
                    ++check[0];
                    if(!check[1] || check[1]>j+1) check[1]=j+1;
                }
                prev=z[j];
            }
        }
        int failbits=0,budget=0,maxone=0;
        Block blocks[246];
        for(int r=0;r<15;r++){
            auto &v=ranges[r];
            int hits[160];
            int m=split(z+off[v[0]]+v[1],z+off[v[2]]+v[3],v[4],check,r,check+6+2*r,hits);
            if(m) failbits|=1<<r;
            maxone=max(maxone,m);
            for(int i=0;i<m;++i) blocks[budget++]={r,hits[2*i],hits[2*i+1]};
        }
        // Lower bound when deleting every alignment incident to one body position.
        // Pack intervals with disjoint physical supports, shortest intervals first.
        sort(blocks,blocks+budget,[](auto x,auto y){
            if(x.j-x.i!=y.j-y.i) return x.j-x.i<y.j-y.i;
            return x.r!=y.r ? x.r<y.r : x.i<y.i;
        });
        bool used[9*M]={};
        int packed=0;
        for(int t=0;t<budget;t++) {
            Block b=blocks[t];
            auto &v=ranges[b.r];
            int p=off[v[0]]+v[1],q=off[v[2]]+v[3];
            bool ok=true;
            for(int j=b.i;j<=b.j;j++) if(used[p+j] || used[q+j]) {ok=false;break;}
            if(ok) {
                for(int j=b.i;j<=b.j;j++) used[p+j]=used[q+j]=true;
                packed++;
            }
        }
        scores[0]=failbits; scores[1]=budget; scores[2]=max(packed,maxone); scores[3]=check[0];
    }
    return count;
}
