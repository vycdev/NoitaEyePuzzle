// Precomputed disagreement masks arrive in lexicographic unordered pair order.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <algorithm>
constexpr int n=116;
uint64_t bad[n][n][54];
int main(){
    int width=getchar();
    assert(width>0&&width<=54);
    for(int i=0;i<n;++i)for(int j=i+1;j<n;++j)
        assert(fread(bad[i][j],8,width,stdin)==size_t(width));
    int best[5]={};
    uint64_t triple[54];
    for(int a=0;a<n;++a)for(int b=a+1;b<n;++b){
        int hits=0;
        for(int p=0;p<width;++p)hits+=__builtin_popcountll(bad[a][b][p]);
        best[2]=std::max(best[2],hits);
        for(int c=b+1;c<n;++c){
            hits=0;
            for(int p=0;p<width;++p){
                triple[p]=bad[a][b][p]|bad[a][c][p]|bad[b][c][p];
                hits+=__builtin_popcountll(triple[p]);
            }
            best[3]=std::max(best[3],hits);
            for(int d=c+1;d<n;++d){
                hits=0;
                for(int p=0;p<width;++p)
                    hits+=__builtin_popcountll(triple[p]|bad[a][d][p]|bad[b][d][p]|bad[c][d][p]);
                best[4]=std::max(best[4],hits);
            }
        }
    }
    printf("%d %d %d\n",best[2],best[3],best[4]);
}
