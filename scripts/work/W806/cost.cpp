// Weighted agreement by expanded named capacities. Minimize unmatched
// observations. A feasible dual with the same objective certifies each cost.
#include <algorithm>
#include <cassert>
#include <cstdint>
using namespace std;
using u8 = unsigned char;
extern "C" int optimum(const u8 *m, int letters, const u8 *wire, const u8 *t, int n) {
    int col[84],nc=0, nr=0;
    for(int x=0;x<letters;x++) for(int j=0;j<m[x];j++) col[++nc]=x;
    int by[83]={}, hits[84][30]={}, cnt[84]={};
    for(int j=0;j<n;j++) {
        int &row=by[wire[j]];
        if(!row) row=++nr;
        hits[row][t[j]]++; cnt[row]++;
    }
    assert(nc<=83 && nc>=nr);
    int cost[84][84];
    for(int i=1;i<=nr;i++)
        for(int j=1;j<=nc;j++)
            cost[i][j]=cnt[i]-hits[i][col[j]];
    int u[84]={}, v[84]={}, at[84]={}, via[84]={};
    for(int i=1;i<=nr;i++) {
        int j=0, gap[84];
        fill(gap,gap+84,999);
        bool in[84]={};
        at[0]=i;
        do {
            in[j]=true;
            int a=at[j], step=999, choice=0;
            for(int z=1;z<=nc;z++) if(!in[z]) {
                int w=cost[a][z]-u[a]-v[z];
                if(w<gap[z]) gap[z]=w,via[z]=j;
                if(gap[z]<step) step=gap[z],choice=z;
            }
            for(int z=0;z<=nc;z++) {
                if(in[z]) u[at[z]]+=step,v[z]-=step;
                else gap[z]-=step;
            }
            j=choice;
        } while(at[j]!=0);
        while(j!=0) {
            int z=via[j];
            at[j]=at[z];
            j=z;
        }
    }
    // Independent primal recount from original observations and dual inequalities.
    int letter[84], dual=0;
    fill(letter,letter+84,-1);
    for(int j=1;j<=nc;j++) {
        assert(v[j]<=0);
        dual+=v[j];
        if(at[j]) {
            assert(letter[at[j]]<0);
            letter[at[j]]=col[j];
        }
    }
    for(int i=1;i<=nr;i++) {
        assert(letter[i]>=0);
        dual+=u[i];
        for(int j=1;j<=nc;j++) assert(u[i]+v[j]<=cost[i][j]);
    }
    int primal=0;
    for(int j=0;j<n;j++) primal+=(letter[by[wire[j]]]!=t[j]);
    assert(primal==dual && primal==-v[0]);
    return primal;
}
