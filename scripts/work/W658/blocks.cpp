#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
using Hist=array<long long,84>;
using Four=array<int,4>;
constexpr Mask all=((Mask)1<<83)-1;
int pop(Mask x) {
    return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
}

vector<Four> lists(int n) {
    vector<Four> v;
    for(int a=0;a<n;++a) for(int b=0;b<n;++b) if(b!=a)
        for(int c=0;c<n;++c) if(c!=a && c!=b)
            for(int d=0;d<n;++d) if(d!=a && d!=b && d!=c)
                v.push_back({a,b,c,d});
    return v;
}

Hist compute(const vector<int>& u,const vector<int>& v,const int d[4][4][9],
             bool transpose) {
    Mask cell[4][4][18][18];
    int n=u.size(), m=v.size();
    for(int i=0;i<4;++i) for(int j=0;j<4;++j)
        for(int x=0;x<n;++x) for(int y=0;y<m;++y) {
            Mask z=0;
            if(!transpose) {
                for(int r:d[i][j]) z |= (Mask)1<<((r+83-u[x]*v[y]%83)%83);
            } else {
                // In the transposed pass align the entire set by circular shift.
                for (int r:d[j][i]) z |= (Mask)1<<r;
                int k=u[x]*v[y]%83;
                z=((z>>k)|(z<<(83-k)))&all;
            }
            cell[i][j][x][y]=z;
        }
    auto outer=lists(n), inner=lists(m);
    Hist hist{};
    for(auto a:outer) {
        Mask sub[4][18];
        for(int j=0;j<4;++j) for(int b=0;b<m;++b)
            sub[j][b]=cell[0][j][a[0]][b]|cell[1][j][a[1]][b]|
                      cell[2][j][a[2]][b]|cell[3][j][a[3]][b];
        for(auto b:inner) {
            auto z=sub[0][b[0]]|sub[1][b[1]]|sub[2][b[2]]|sub[3][b[3]];
            ++hist[pop(z)];
        }
    }
    return hist;
}

int main() {
    int n,m;
    while(cin>>n>>m) {
        assert(4<=n && n<=18 && 4<=m && m<=18);
        vector<int> u(n),v(m);
        for(auto &x:u) cin>>x;
        for(auto &x:v) cin>>x;
        int d[4][4][9];
        for(auto &row:d) for(auto &cell:row) for(auto &x:cell) cin>>x;
        auto hist=compute(u,v,d,false);
        assert(hist==compute(v,u,d,true));
        for(auto x:hist) cout<<x<<' ';
        cout<<endl;
    }
}
