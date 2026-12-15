// Route B. Read whole panels. Form forward transitions from the reset pair.
// Partition primitive rows under all units. For each representative and
// feedback pair, increment a histogram of the emitted residues in wire order.
#include <cstdint>
#include <numeric>
#include <utility>
#include <vector>
#include <cassert>
#include <cstdio>
using namespace std;
constexpr int m=82;
int main() {
    bool covered[m][m]={};
    vector<pair<int,int>> reps;
    int a0=0, b0=0, both=0;
    for(int x=0;x<m;x++) for(int y=0;y<m;y++){
        if(gcd(gcd(x,y),m)!=1) continue;
        ++a0;
        if(gcd(x,m)>1 && gcd(y,m)>1) ++both;
        if(covered[x][y]) continue;
        reps.emplace_back(x,y);
        for(int k=1;k<m;k++) if(gcd(k,m)==1){
            auto& flag=covered[k*x%m][k*y%m];
            assert(!flag); flag=true; ++b0;
        }
        putchar(x);putchar(y);
    }
    assert(both==80 && a0==5040 && b0==a0 && reps.size()==126);
    int p;
    while(scanf("%d",&p)==1){
        vector<int> x,y,u,v;
        while(p--){
            int size,last=0,other=0;
            if(scanf("%d",&size)!=1) return 1;
            for(int i=0;i<size;i++){
                int c;
                if(scanf("%d",&c)!=1 || c<0 || c>=m) return 2;
                if(i%2==0){
                    if(i+1<size) x.push_back(c);
                }else{
                    y.push_back(c);
                    u.push_back(last); v.push_back(other);
                    last=x.back(); other=c;
                }
            }
        }
        int n=x.size();
        assert(n>0 && n<65535 && x.size()==y.size());
        vector<unsigned char> U(m*n),V(m*n),cur(n),sub(n);
        for(int c=0;c<m;c++) for(int i=0;i<n;i++){
            U[c*n+i]=c*u[i]%m;
            V[c*n+i]=c*v[i]%m;
        }
        // Three reduced terms total less than 3m. Replicate the
        // residue index and use a single histogram for each row.
        unsigned char index[3*m];
        for(int i=0;i<3*m;i++) index[i]=i%m;
        for(auto [a,b]:reps){
            for(int i=0;i<n;i++) cur[i]=(a*x[i]+b*y[i])%m;
            uint16_t result[m][m][3]={};
            for(int c=0;c<m;c++){
                for(int i=0;i<n;i++) sub[i]=cur[i]+U[c*n+i];
                for(int d=0;d<m;d++){
                    uint16_t count[m]={};
                    const auto *add=V.data()+d*n;
                    int width=0;
                    auto h=result[c][d];
                    int bound[3]={27,30,37};
                    for(int k=0,i=0;k<3;k++){
                        while(i<n && width<=bound[k]){
                            width+=(count[index[sub[i]+add[i]]]++==0);
                            ++i;
                        }
                        if(width<=bound[k]) break;
                        h[k]=i;
                    }
                }
            }
            if(fwrite(result,1,sizeof result,stdout)!=sizeof result) return 3;
        }
        fflush(stdout);
    }
}
