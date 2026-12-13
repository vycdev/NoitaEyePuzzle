// Independent full-vector replay. For each sign enumerate only its own
// distinct neighbors, then test each neighbor against higher-numbered signs.
#include <cstdint>
#include <cassert>
#include <algorithm>
extern "C" void recount(const unsigned char *w,const int *edge,int *result) {
    std::fill(result,result+3403,0);
    for(int row=0; row<200; ++row,w+=1027) {
        uint8_t has[83][166]={};
        uint8_t neighbors[83][166],size[83]={};
        for(int j=0;j<429;++j){
            int x=w[edge[j]],y=w[edge[j]+1];
            assert(x!=y && x<83 && y<83);
            if(!has[x][y]) {
                has[x][y]=has[y][x+83]=1;
                neighbors[x][size[x]++]=y;
                neighbors[y][size[y]++]=83+x;
            }
        }
        int k=0;
        for(int x=0;x<83;++x){
            int sum[83]={};
            for(int j=0;j<size[x];++j){
                int n=neighbors[x][j];
                for(int y=x+1;y<83;++y) sum[y]+=has[y][n];
            }
            for(int y=x+1;y<83;++y) result[k++]+=(row?-1:199)*sum[y];
        }
        assert(k==3403);
    }
}
