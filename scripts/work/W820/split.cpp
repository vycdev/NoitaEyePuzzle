#include "graphs.hpp"
#include <bitset>
struct Entry {int rank,h,s,panel;};
using Splits=bitset<256>;
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Splits separate[9][9];
    for(int i=0;i<9;i++)for(int j=0;j<9;j++)
        for(int z=1;z<=255;z++)separate[i][j][z]=(((2*z>>i)^(2*z>>j))&1);
    int p,n,L,mode,q,count,k;
    while(cin>>p>>n>>L>>mode>>q>>count>>k){
        List widths(k);
        for(int& v:widths)cin>>v;
        assert(L<63 && n<=82);
        vector<vector<Entry>> by(n);
        for(int j=0;j<count;j++){
            Entry v;
            cin>>v.rank>>v.h>>v.s>>v.panel;
            by[v.rank].push_back(v);
        }
        // A. Same-rank pairs forbidden inside each family.
        U internal[512][82]{},paired[9][9][82]{};
        for(int y=0;y<n;y++){
            auto &row=by[y];
            for(int i=0;i<int(row.size());i++)for(int j=0;j<i;j++){
                auto a=row[i],b=row[j];
                if(a.h%q!=b.h%q || a.s==b.s)continue;
                U bad=0;
                for(int m=2;m<=L;m++)
                    if(bin(a.s,m,p,mode)!=bin(b.s,m,p,mode))bad|=U(1)<<(m-1);
                paired[a.panel][b.panel][y]|=bad;
                paired[b.panel][a.panel][y]|=bad;
            }
        }
        for(int mask=1;mask<512;mask++){
            int i=first(mask);
            for(int y=0;y<n;y++){
                U bad=internal[mask^(1<<i)][y];
                for(int f=mask;f;f&=f-1)bad|=paired[i][first(f)][y];
                internal[mask][y]=bad;
            }
        }
        // B. Assign panels to ordinal buckets, then intersect cut
        // bitmaps for every pair of different buckets within a class.
        U sizes[256][82]{};
        for(int y=0;y<n;y++)for(int m=1;m<=L;m++){
            int members[83][64]{};
            List touched;
            for(auto v:by[y]){
                int h=v.h%q;
                int digit=(2*U(v.s)*(m-mode)+U(p)*mode)/(2*U(p));
                if(!members[h][digit])touched.push_back(64*h+digit);
                members[h][digit]|=1<<v.panel;
            }
            Splits allowed;
            allowed.set();
            for(int i:touched)for(int j:touched)if(i<j && i/64==j/64){
                int f=members[i/64][i%64],g=members[j/64][j%64];
                for(int x=f;x;x&=x-1)for(int t=g;t;t&=t-1)
                    allowed&=separate[first(x)][first(t)];
            }
            for(int z=1;z<=255;z++)if(allowed[z])sizes[z][y]|=U(1)<<(m-1);
        }
        for(int z=1;z<=255;z++){
            for(int y=0;y<n;y++)
                assert(sizes[z][y]==(((U(1)<<L)-1)&~(internal[2*z][y]|internal[511^2*z][y])));
            for(int A:widths){
                int cap=n-A+1;
                List limits(n);
                for(int y=0;y<n;y++)limits[y]=64-__builtin_clzll(sizes[z][y]&((U(1)<<cap)-1));
                sort(limits.begin(),limits.end());
                int lo=0;
                for(int i=0;i<n;i+=limits[i])++lo;
                List suffix(n+1,n);
                suffix[n]=0;
                for(int i=n-1;i>=0;i--)
                    for(int t=i+1;t<=min(n,i+limits[i]);t++)suffix[i]=min(suffix[i],1+suffix[t]);
                assert(lo==suffix[0]);
                cout<<lo<<' ';
            }
        }
        cout<<'\n';
    }
}
