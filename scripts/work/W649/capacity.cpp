// q, y arrive grouped by phase. No keys or text leave this calculation.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <numeric>
#include <vector>
using namespace std;
constexpr int N=83;
using Hist=array<int,N>;
using Class=array<int,20>;
using Vec=array<int,4>;
int cls[3][N];
Class caps[3][4];

void init(){
    for(int x=0;x<N;x++){
        cls[1][x]=__builtin_popcount(x);
        cls[2][x]=4*__builtin_popcount(x&85)+__builtin_popcount(x&42);
    }
    for(int j=0;j<4;j++){
        int n; assert(scanf("%d",&n)==1);
        while(n--){
            int x; assert(scanf("%d",&x)==1 && x>=0 && x<N);
            for(int c=0;c<3;c++) caps[c][j][cls[c][x]]++;
        }
    }
}

// Fill quota by descending bin frequency. Second method integrates the
// number of slots covered at each level, via a separate class calculation.
Vec sorted_cost(const Hist &h,int c,int b){
    array<vector<int>,20> lists;
    Vec cost{};
    for(int x=0;x<N;x++)
        if(h[(x+b)%N]) lists[cls[c][x]].push_back(h[(x+b)%N]);
    for(int i=0;i<20;i++){
        auto &v=lists[i];
        sort(v.rbegin(),v.rend());
        for(int j=0;j<4;j++)
            for(int k=caps[c][j][i];k<(int)v.size();k++) cost[j]+=v[k];
    }
    return cost;
}

int group(int c,int x){
    int a=0,b=0;
    for(int i=0;i<7;i++,x/=2)
        (i%2 ? b : a)+=x%2;
    return c==2?4*a+b:c==1?a+b:0;
}

Vec layers(const Hist &h,int c,int b){
    Class counts{};
    Vec cost{};
    // Each occupied label contributes once to every level it reaches.
    vector<Class> levels(*max_element(h.begin(),h.end()),counts);
    for(int y=0;y<N;y++){
        int id=group(c,(y-b+N)%N);
        for(int i=0;i<h[y];i++) levels[i][id]++;
    }
    for(const auto &level:levels)
        for(int g=0;g<20;g++)
            for(int j=0;j<4;j++) cost[j]+=max(0,level[g]-caps[c][j][g]);
    return cost;
}

int main(){
    init();
    int mode;
    while(scanf("%d",&mode)==1){
        int n;
        assert(scanf("%d",&n)==1 && n>=0);
        vector<pair<int,int>> cells(n);
        for(auto &p:cells) assert(scanf("%d%d",&p.first,&p.second)==2);
        // mode -1 unrestricted only, -2 all, otherwise supplied drift and intercept
        int intercept=0;
        if(mode>=0) assert(scanf("%d",&intercept)==1);
        for(int d=0;d<N;d++){
            if(mode>=0 && d!=mode) continue;
            Hist h{},other{};
            for(auto p:cells){
                h[(p.second+(N-d)*p.first)%N]++;
                int z=p.second;
                for(int k=0;k<p.first;k++){
                    z-=d;
                    if(z<0) z+=N;
                }
                other[z]++;
            }
            assert(h==other);
            printf("%d",int(count_if(h.begin(),h.end(),[](int x){return x>0;})));
            for(int c=0;c<(mode==-1?1:3);c++){
                Vec best{n,n,n,n};
                for(int b=0;b<(c?N:1);b++){
                    if(mode>=0 && c && b!=intercept) continue;
                    Vec cost=sorted_cost(h,c,b);
                    assert(cost==layers(other,c,b));
                    for(int j=0;j<4;j++) best[j]=min(best[j],cost[j]);
                }
                for(int j=0;j<4;j++) printf(" %d",best[j]);
            }
            puts("");
        }
    }
}
