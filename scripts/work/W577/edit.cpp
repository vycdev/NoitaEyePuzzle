// Unit-cost deletions, insertions, and wildcard diagonals.
// Branch over the next pair of retained positions. The minimum cost of a
// rectangle with no retained pair is max(height,width).
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <cstdint>
using namespace std;
using Line=vector<int>;
Line read(){
    int n;cin>>n;
    Line v(n);
    for(auto &c:v)cin>>c;
    return v;
}
struct Solver {
    int n,m;
    Line t,x;
    unsigned src[83]={},dst[83]={};
    int a[32],b[32],kept=0;
    uint64_t nodes=0;
    bool fixed;
    int types[32]={},remaining[32][83]={},counts[83][64]={};
    int suffix[32][32]={};
    Solver(Line u,Line v,bool both):n(u.size()),m(v.size()),t(u),x(v),fixed(both){
        assert(n<32&&m<63);
        for(int i=n-1;i>=0;i--){
            copy(remaining[i+1],remaining[i+1]+83,remaining[i]);
            remaining[i][t[i]]++;
            for(int c=0;c<83;c++)if(remaining[i][c]){
                suffix[i][types[i]++]=c;
            }
        }
        for(int c=0;c<83;c++)for(int j=0;j<m;j++)counts[c][j+1]=counts[c][j]+(v[j]==c);
    }
    bool possible(int i,int j,int d){
        // Optimistically give every previously unused token one free match.
        // Extra copies require extra occurrences in unused wire classes.
        int r=n-i,stop=min(m,j+r+d);
        int unseen=0;
        int lost=0;
        for(int k=0;k<types[i];k++){
            int c=suffix[i][k];
            if(!src[c]){
                unseen+=remaining[i][c]-1;
                continue;
            }
            int q=x[b[__builtin_ctz(src[c])]];
            int avail=counts[q][stop]-counts[q][j];
            lost+=max(0,remaining[i][c]-avail);
            if(lost>d)return false;
        }
        if(lost+unseen<=d)return true;
        // Count only non-first uses of as-yet unused signs.
        unsigned __int128 seen=0;
        int dupl=0;
        for(int p=j;p<stop;p++)if(!dst[x[p]]){
            auto bit=(static_cast<unsigned __int128>(1)<<x[p]);
            if(seen&bit)dupl++;
            seen|=bit;
        }
        return lost+unseen-dupl<=d;
    }
    bool visit(int i,int j,int d,int used){
        nodes++;
        if(n-i>m-j+d||(fixed&&m-j>n-i+d))return false;
        if(used && n-i<=d && (!fixed||m-j<=d)){
            kept=used;
            return true;
        }
        if(i==n||j==m)return false;
        if(d>0 && !possible(i,j,d))return false;
        for(int cost=0;cost<=d;cost++){
            for(int p=0;p<=cost&&i+p<n;p++){
                int l=i+p,c=t[l];
                for(int q=p<cost?cost:0;q<=cost&&j+q<m;q++){
                    int r=j+q,e=x[r];
                    if(src[c]!=dst[e])continue;
                    a[used]=l;b[used]=r;
                    unsigned bit=1u<<used;
                    src[c]|=bit;dst[e]|=bit;
                    bool ok=visit(l+1,r+1,d-cost,used+1);
                    src[c]^=bit;dst[e]^=bit;
                    if(ok)return true;
                }
            }
        }
        return false;
    }
};
#ifndef EDIT_LIBRARY
int main(){
    int bound,fixed;
    while(cin>>bound>>fixed){
        Line t=read(),x=read();
        Solver sol(t,x,fixed);
        int d=0;
        for(;d<=bound;d++)if(sol.visit(0,0,d,0))break;
        cout<<d<<" "<<sol.nodes;
        for(int k=0;k<sol.kept;k++)cout<<" "<<sol.a[k]<<" "<<sol.b[k];
        cout<<endl;
    }
}
#endif
