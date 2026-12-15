// Index conflicting order requirements. One bit per source offset, duplicate
// excerpts kept. Signature variants are existential, combined by bitwise OR.
#include <cstdint>
#include <ctime>
#include <vector>
#include <algorithm>
using namespace std;
using U=uint64_t;
using S=uint16_t;
using B=unsigned char;
using Mask=vector<U>;
struct Demand {int x,i,j;};
extern "C" int compatible(int n,int width,int alt,const B *sizes,int alphabet,
                         const B *first,const S *left,const S *right,int reverse,
                         int *out,double budget) {
    auto begin=clock();
    vector<Demand> code;
    for(int x=0;x<alphabet;++x)
        for(int i=0;i<sizes[x];++i)
            for(int j=0;j<sizes[x];++j)
                code.push_back({x,i,j});
    int words=(n+63)/64, M=code.size();
    vector<Mask> begin_with(alphabet,Mask(words));
    for(int l=0;l<n;l++) begin_with[first[l]][l/64]|=U(1)<<(l%64);
    vector<Mask> lookup(alt*(M+1),Mask(words));
    for(int k=0;k<alt;k++) {
        vector<Mask> has(M,Mask(words));
        Mask live(words);
        for(int r=0;r<n;r++) {
            auto row=right+(r*3+k)*width;
            if(row[0]==65535) continue;
            live[r/64]|=U(1)<<(r%64);
            for(int j=0;j<width && row[j]!=65535;j++)
                has[row[j]][r/64]|=U(1)<<(r%64);
        }
        for(int u=0;u<M;u++) {
            auto a=code[u];
            auto &dst=lookup[k*(M+1)+u];
            if(!reverse) dst=live;
            for(int v=0;v<M;v++) {
                auto b=code[v];
                if(a.x!=b.x) continue;
                if(!reverse) {
                    if((a.i<b.i)==(a.j<b.j) && (a.i>b.i)==(a.j>b.j)) continue;
                    for(int j=0;j<words;j++) dst[j]&=~has[v][j];
                } else {
                    if((a.j-b.j)*(a.i-b.i)>0 || (a.i==b.i && a.j==b.j)) continue;
                    for(int j=0;j<words;j++) dst[j]|=has[v][j];
                }
            }
            if(reverse) for(int j=0;j<words;j++) dst[j]|=~live[j];
        }
    }
    Mask acc(words),temp(words);
    for(int l=0;l<n;l++) {
        if(l%512==0 && double(clock()-begin)/CLOCKS_PER_SEC>=budget) return 0;
        fill(acc.begin(),acc.end(),U(0));
        for(int i=0;i<alt;i++) {
            auto row=left+(l*3+i)*width;
            if(row[0]==65535) continue;
            for(int k=0;k<alt;k++) {
                temp=lookup[k*(M+1)+row[0]];
                for(int u=1;u<width && row[u]!=65535;u++) {
                    const auto &m=lookup[k*(M+1)+row[u]];
                    if(reverse) {
                        for(int j=0;j<words;j++) temp[j]|=m[j];
                    } else {
                        for(int j=0;j<words;j++) temp[j]&=m[j];
                    }
                }
                if(reverse) {
                    for(int j=0;j<words;j++) acc[j]|=~temp[j];
                } else {
                    for(int j=0;j<words;j++) acc[j]|=temp[j];
                }
            }
        }
        int total=0,same=0;
        auto &x=begin_with[first[l]];
        for(int j=0;j<words;j++) {
            total+=__builtin_popcountll(acc[j]);
            same+=__builtin_popcountll(acc[j]&x[j]);
        }
        out[2*l]=total; out[2*l+1]=same;
    }
    return 1;
}
