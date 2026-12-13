// Exhaust all legal source supports by listing forbidden rank subsets.
// u,v,w range over ciphertext ranks, never inferred source labels.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
using namespace std;
using Mask=unsigned __int128;
using Pair=pair<int,int>;
constexpr int M=83;
Mask one(int x){return Mask(1)<<x;}
int low(Mask x){
    return uint64_t(x)?__builtin_ctzll(uint64_t(x)):64+__builtin_ctzll(uint64_t(x>>64));
}
Mask single,two[M],three[M][M],four[M][M][M];
Pair inv[M][M];
int seen[M][M],n;
void forbid(Mask set){
    int i=low(set);set&=set-1;
    if(!set){single|=one(i);return;}
    int j=low(set);set&=set-1;
    if(!set){two[i]|=one(j);return;}
    int k=low(set);set&=set-1;
    if(!set){three[i][j]|=one(k);return;}
    four[i][j][k]|=set;
}
uint64_t counts[M+1];
int stackrank[M],record,witness[M];
void search(int m,Mask available){
    counts[m]++;
    if(m>record){record=m;copy_n(stackrank,m,witness);}
    while(available){
        int k=low(available);available&=available-1;
        Mask bad=two[k];
        for(int j=0;j<m;j++){
            bad|=three[stackrank[j]][k];
            for(int i=0;i<j;i++)bad|=four[stackrank[i]][stackrank[j]][k];
        }
        stackrank[m]=k;
        search(m+1,available&~bad);
    }
}
void solve(int restricted){
    single=0;
    fill_n(two,M,0);
    for(auto& row:three) fill_n(row,M,0);
    for(auto& mat:four)for(auto& row:mat)fill_n(row,M,0);
    for(int q=0;q<n;q++){
        auto [x,y]=inv[q][q];
        if(!restricted||x!=y) forbid(one(x)|one(y));
        for(int u=0;u<n;u++){
            auto [a,b]=inv[u][q];
            if(restricted&&a==b)continue;
            for(int v=0;v<n;v++){
                auto [c,d]=inv[q][v];
                if(restricted&&(b==c||c==d))continue;
                forbid(one(a)|one(b)|one(c)|one(d));
            }
        }
    }
    record=0;fill_n(counts,M+1,0);
    search(0,(one(n)-1)&~single);
    cout<<record;
    for(int i=0;i<=record;i++)cout<<' '<<counts[i];
    for(int i=0;i<record;i++)cout<<' '<<witness[i];
    cout<<'\n'<<flush;
}
int main(){
    int r[4],c[4],run=0;
    while(cin>>n){
        ++run;
        for(int i=0;i<4;i++)cin>>r[i]>>c[i];
        for(int x=0;x<n;x++)for(int y=0;y<n;y++){
            int u=x,v=y;
            for(int i=0;i<4;i++){
                int t=(u+(v+r[i])*(v+r[i])+c[i])%n;
                u=v;v=t;
            }
            assert(seen[u][v]!=run);
            seen[u][v]=run;inv[u][v]={x,y};
        }
        solve(0);solve(1);
    }
}
