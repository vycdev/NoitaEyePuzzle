// Read one name and a full body (including 66) per line.
// Enumerate ordered word starts, cutting branches at the first ownership conflict.
#include <iostream>
#include <sstream>
#include <string>
#include <algorithm>
#include <cassert>
using namespace std;
string text = "HAHMOVOISANOATHISSEEMSDANGEROUS";
constexpr int offsets[] = {0,5,8,13,17,22,31};
string panel;
int body[256], owner[256], glyph[31], starts[6], length;
long long tally, kept;

void classify(int bound) {
    ++kept;
    int capacity = 0, cyc[2]={1,1}, common[2]={31,31};
    for (char c='A'; c<='Z'; ++c) {
        int vals[31], n=0, left=0, distinct=0;
        for (int i=0;i<31;++i) if(text[i]==c) {
            if (find(vals,vals+n,glyph[i])==vals+n) ++distinct;
            vals[n++]=glyph[i];
            if (i<13) ++left;
        }
        if (!n) continue;
        capacity = max(capacity,distinct);
        for (int restart=0;restart<=1;++restart) {
            int mask=0;
            for (int p=1;p<=5;++p) {
                bool ok=true;
                for (int i=0;i<n;++i) for(int j=0;j<i;++j) {
                    int a=i-(restart && i>=left?left:0);
                    int b=j-(restart && j>=left?left:0);
                    if ((vals[i]==vals[j])!=(a%p==b%p)) ok=false;
                }
                if (ok) mask |= 1<<(p-1);
            }
            if (!mask) cyc[restart]=0;
            common[restart] &= mask;
        }
    }
    cout<<panel;
    for(int s:starts) cout<<' '<<s;
    cout<<' '<<bound<<' '<<capacity<<' '<<cyc[0]<<' '<<cyc[1]<<' '<<common[0]<<' '<<common[1]<<'\n';
}

void visit(int k,int lo,int bound) {
    const int a=offsets[k], b=offsets[k+1];
    for(int s=lo;s<=length-(31-a);++s) {
        starts[k]=s;
        int ties=bound, added[9], count=0;
        int i=a;
        for(;i<b;++i) {
            int y=body[s+i-a];
            if(owner[y]!=-1 && text[owner[y]]!=text[i]) break;
            if(owner[y]==-1) {
                owner[y]=i;
                added[count++]=y;
            }
            if(i>=13 && owner[y]<13) ++ties;
            glyph[i]=y;
        }
        if(i==b) {
            if(k<5) visit(k+1,s+b-a,ties);
            else {
                ++tally;
                if(ties>=4) classify(ties);
            }
        }
        while(count) owner[added[--count]]=-1;
    }
}

int main(int argc, char**) {
    string line;
    while(getline(cin,line)) {
        istringstream row(line);
        row>>panel;
        if(argc>1) row>>text;
        length=0;
        int y;
        while(row>>y) {
            assert(y>=0 && y<256 && length<256);
            body[length++]=y;
        }
        fill(owner,owner+256,-1);
        tally=kept=0;
        visit(0,1,0);
        cerr<<panel<<' '<<tally<<' '<<kept<<'\n';
    }
}
