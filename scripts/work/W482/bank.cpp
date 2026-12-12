// Screen the full synthetic wires only for legal 27-site membership.
// Input glyphs are numbered by reset position. Output all survivors
// and periodic rejection witnesses for independent Python replay.
#include <cstdio>
#include <algorithm>
#include <cstdint>

using byte = unsigned char;
constexpr int N=83;
byte base[N], inv[N], glyph[9][137];
int len[9], packet;
long long serial;
int total[4], passed[4];

int test() {
    // back/forward represent H^-1,H in reset coordinates. H is updated
    // after each emission. jump applies eight inverse base steps.
    byte jump[N], tmp[N], seen[N]={};
    for (int j=0;j<N;++j) jump[j]=inv[inv[j]];
    for (int j=0;j<N;++j) tmp[j]=jump[jump[j]];
    for (int j=0;j<N;++j) jump[j]=tmp[tmp[j]];
    int used=0, step=0;
    for (int i=0;i<9;++i) {
        byte back[N], fwd[N];
        for (int j=0;j<N;++j) back[j]=fwd[j]=j;
        byte z=0;
        for (int t=1;t<=len[i];++t) {
            ++step;
            byte x=glyph[i][t-1], y=back[x], r=y;
            for (int k=t>>3;k;--k) r=jump[r];
            for (int k=t&7;k;--k) r=inv[r];
            if (r==0 || base[r]==0) return step;
            used += !seen[r];
            if (used>27) return step;
            seen[r]=1;
            z=base[z];
            byte g=fwd[z];
            fwd[z]=x; fwd[y]=g;
            back[x]=z; back[g]=y;
        }
    }
    return 0;
}

void trial(int kind,int a=-1,int b=-1,int c=-1,int d=-1) {
    if (a>=0) std::swap(base[a],base[b]);
    if (c>=0) std::swap(base[c],base[d]);
    if (a>=0) {inv[base[a]]=a; inv[base[b]]=b;}
    if (c>=0) {inv[base[c]]=c; inv[base[d]]=d;}
    int fail=test();
    ++total[kind]; passed[kind]+=!fail;
    if (!fail || serial%10007==0)
        printf("%d %d %d %d %d %d %d\n",packet,kind,a,b,c,d,fail);
    ++serial;
    if (c>=0) std::swap(base[c],base[d]);
    if (a>=0) std::swap(base[a],base[b]);
    if (a>=0) {inv[base[a]]=a; inv[base[b]]=b;}
    if (c>=0) {inv[base[c]]=c; inv[base[d]]=d;}
}

int main() {
    for (packet=0;packet<24;++packet) {
        int x;
        for (int j=0;j<N;++j) {
            if(scanf("%d",&x)!=1) return 1;
            base[j]=x;inv[x]=j;
        }
        for(int i=0;i<9;++i) {
            if(scanf("%d",&len[i])!=1 || len[i]>137) return 2;
            for(int j=0;j<len[i];++j) {
                if(scanf("%d",&x)!=1) return 3;
                glyph[i][j]=x;
            }
        }
        serial=0;
        for(int k=0;k<4;++k) total[k]=passed[k]=0;
        trial(0);
        for(int a=0;a<N;++a) for(int b=a+1;b<N;++b) {
            trial(1,a,b);
            for(int c=b+1;c<N;++c) {
                trial(2,a,b,b,c); trial(2,b,c,a,b);
                for(int d=c+1;d<N;++d) {
                    trial(3,a,b,c,d); trial(3,a,c,b,d); trial(3,a,d,b,c);
                }
            }
        }
        for(int k=0;k<4;++k)
            printf("%d -1 %d %d %d\n",packet,k,total[k],passed[k]);
        fflush(stdout);
        fprintf(stderr,"%d %lld %d %d %d\n",packet,serial,passed[1],passed[2],passed[3]);
    }
}
