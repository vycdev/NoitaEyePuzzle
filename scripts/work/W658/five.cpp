#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
using Hist=array<long long,84>;
using Grid=array<array<Mask,5>,5>;
using Choice=array<int,5>;
constexpr Mask all=((Mask)1<<83)-1;
int pop(Mask x) {
    return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
}

struct Bound {
    Mask table[5][5][18][18];
    Mask stripe[5][18];
    int n,m,limit;
    long long remain[6]{1,1,1,1,1,1};
    Hist count{};
    long long accounted=0;
    bool reverse;
    Choice a;
    Bound(vector<int> u,vector<int> v,const Grid& g,int cap,bool rev):
            n(u.size()),m(v.size()),limit(cap),reverse(rev) {
        for(int i=4;i>=0;--i) remain[i]=remain[i+1]*(m-i);
        for(int i=0;i<5;++i) for(int j=0;j<5;++j)
            for(int x=0;x<n;++x) for(int y=0;y<m;++y) {
                int k=u[x]*v[y]%83;
                if(!rev) {
                    Mask z=g[i][j];
                    table[i][j][x][y]=((z>>k)|(z<<(83-k)))&all;
                } else {
                    // Reverse axis order, intersect missing symbols.
                    Mask z=all;
                    for(int t=0;t<83;++t)
                        if ((g[4-j][4-i]>>t)&1) z^=(Mask)1<<((t+83-k)%83);
                    table[i][j][x][y]=z;
                }
            }
    }
    template<bool rev> void inner(int depth,int available,Mask z) {
        for(int bits=available;bits;bits&=bits-1) {
            int b=__builtin_ctz(bits);
            Mask next=rev?(z&stripe[depth][b]):(z|stripe[depth][b]);
            int size=rev?83-pop(next):pop(next);
            if(size>limit) accounted+=remain[depth+1];
            else if(depth==4) { ++count[size]; ++accounted; }
            else inner<rev>(depth+1,available^(1<<b),next);
        }
    }
    template<bool rev> void outer(int i,int available) {
        if(i<5) {
            for(int bits=available;bits;bits&=bits-1) {
                a[i]=__builtin_ctz(bits);
                outer<rev>(i+1,available^(1<<a[i]));
            }
            return;
        }
        for(int j=0;j<5;++j) for(int y=0;y<m;++y) {
            Mask z=rev?all:0;
            for(int r=0;r<5;++r) {
                auto cell=table[r][j][a[r]][y];
                z=rev?(z&cell):(z|cell);
            }
            stripe[j][y]=z;
        }
        inner<rev>(0,(1<<m)-1,rev?all:0);
    }
    Hist run() {
        if(reverse) outer<true>(0,(1<<n)-1); else outer<false>(0,(1<<n)-1);
        long long full=remain[0];
        for(int i=0;i<5;++i) full*=n-i;
        assert(full==accounted);
        return count;
    }
};
int main() {
    int n,m,cap;
    while(cin>>n>>m>>cap) {
        vector<int> u(n),v(m);
        for(auto &x:u) cin>>x;
        for(auto &x:v) cin>>x;
        Grid grid{};
        for(auto &row:grid) for(auto &cell:row) {
            int size;cin>>size;
            while(size--) {int r;cin>>r;cell|=(Mask)1<<r;}
        }
        auto hist=Bound(u,v,grid,cap,false).run();
        assert(hist==Bound(v,u,grid,cap,true).run());
        for(auto x:hist) cout<<x<<' ';
        cout<<endl;
    }
}
