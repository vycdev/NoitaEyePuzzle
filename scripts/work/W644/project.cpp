// Same two propagation searches as reach.py, with residue sets in 128-bit masks.
#include <cstdint>
#include <array>
#include <vector>
#include <iostream>
#include <algorithm>
using namespace std;
using Bits=__uint128_t;
using Mask=uint32_t;
using Domains=array<Mask,90>;
constexpr Bits full83=(Bits(1)<<83)-1;
inline Bits combine(Bits a,Bits b){
    if(a==full83 || b==full83)return full83;
    Bits out=0;
    while(a && out!=full83){
        unsigned i=uint64_t(a)?__builtin_ctzll(uint64_t(a)):64+__builtin_ctzll(uint64_t(a>>64));
        out|=((b<<i)&full83)|(b>>(83-i));
        a&=a-1;
    }
    return out;
}
struct Term {int i;int factor;};
struct Row {int z;vector<Term> terms;};
int n,w,rev,nodes;
vector<Row> rows;
array<bool,90> used;
Bits contrib[83][30], need[83][83][30];
int dfs(Domains d){
    if(++nodes>100000)return -1;
    bool changed=true;
    while(changed){
        changed=false;
        for(auto& row:rows){
            Bits p[91],v[90];p[0]=1;
            int k=0;
            for(auto [i,c]:row.terms){
                Bits val=0;
                for(Mask m=d[i];m;m&=m-1)val|=contrib[c][__builtin_ctz(m)];
                v[k]=val;
                p[k+1]=combine(p[k],val);
                k++;
            }
            if(!(p[k]>>row.z&1))return 0;
            Bits suffix=1;
            while(k>0){
                k--;
                auto [i,c]=row.terms[k];
                if((d[i]&(d[i]-1)) && p[k]!=full83 && suffix!=full83){
                    Bits both=combine(p[k],suffix);
                    if(both!=full83){
                        Mask next=0;
                        for(Mask m=d[i];m;m&=m-1)
                            if(need[c][row.z][__builtin_ctz(m)]&both)next|=m&-m;
                        if(!next)return 0;
                        if(next!=d[i]){changed=true;d[i]=next;}
                    }
                }
                suffix=combine(suffix,v[k]);
            }
        }
    }
    int pick=-1,best=31;
    for(int k=0;k<n;k++){
        int i=rev?n-1-k:k;
        int len=__builtin_popcount(d[i]);
        if((used[i]) && len>1 && len<best){best=len;pick=i;}
    }
    if(pick<0)return 1;
    for(Mask m=d[pick];m;){
        int j=rev?31-__builtin_clz(m):__builtin_ctz(m);
        d[pick]=1u<<j;
        m-=d[pick];
        int ans=dfs(d);
        if(ans!=0)return ans;
    }
    return 0;
}
int main(){
    for(int c=1;c<83;c++)for(int j=0;j<30;j++){
        contrib[c][j]=Bits(1)<<(c*j%83);
        for(int z=0;z<83;z++)need[c][z][j]=Bits(1)<<((83+z-c*j%83)%83);
    }
    int count;
    while(cin>>n>>w>>rev>>count){
        nodes=0;used.fill(false);
        rows.clear();
        for(int r=0;r<count;r++){
            Row row;
            for(int i=0;i<n;i++){
                int c;cin>>c;
                if(c){row.terms.push_back({i,c});used[i]=true;}
            }
            cin>>row.z;
            rows.push_back(row);
        }
        Domains init;
        init.fill((1u<<w)-1);
        int answer=dfs(init);
        cout<<answer<<" "<<nodes<<endl;
    }
}
