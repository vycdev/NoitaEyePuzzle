// Inputs: alphabetic letter IDs 1..255 separated by zero. No runo crossing.
#include <cstdint>
#include <vector>
#include <algorithm>
using namespace std;
struct Cell {int id, first, last;};
extern "C" void scan(const unsigned char *s, int n, int runs, const unsigned char *g,
                     int *out, int *hits) {
    vector<Cell> a;
    a.reserve(n);
    for(int i=0;i<n;++i) {
        if(!s[i]) continue;
        int stop=i;
        if(runs && !a.empty() && a.back().id%256==s[i]) {
            a.back().last=stop;
            a.back().id+=256;
        } else a.push_back({s[i],i,stop});
    }
    const int m=int(a.size());
    vector<char> word(m);
    for(int i=0;i+9<=m;i++){
        int l=a[i].first,r=a[i+8].last;
        word[i]=(!l||!s[l-1])&&(r==n-1||!s[r+1])&&
            find(s+l,s+r+1,0)==s+r+1;
    }
    for(int i=0;i+37<=m;i++){
        out[0]++;
        int w=word[i] && word[i+28];
        out[1]+=w;
        auto eq=[&](int j){return a[i+j].id==a[i+j+28].id;};
        if(!(eq(0)&&eq(2)&&eq(4)&&eq(5)&&eq(7)&&eq(8))) continue;
        int full=eq(1)&&eq(3)&&eq(6);
        if(hits) hits[out[2]]=i;
        out[2]++; out[3]+=full; out[4]+=w; out[5]+=w*full;
        int err=0,train=0,bound=0,types=0;
        for(int j=0;j<37;j++){
            bool seen=false,old=false;
            for(int k=0;k<j;k++){
                bool same=a[i+k].id==a[i+j].id;
                if(same!=(g[k]==g[j])) ++err;
                if(same && k<28) seen=true;
                if(same && k>=28) old=true;
            }
            if(j==27) train=err;
            if(j>=28 && seen) {bound++; if(!old) types++;}
        }
        out[6]+=!train;
        out[7]+=!train && bound>=6;
        out[8]+=!err && bound>=6;
        out[9]+=!err && bound>=6 && w;
        out[10]+=!err && bound>=6 && w && full;
        out[11]=min(out[11],err);
        if(w) out[12]=min(out[12],err);
        if(w && full) out[13]=min(out[13],err);
        out[14]+=!err && types>=6 && w && full;
    }
}
