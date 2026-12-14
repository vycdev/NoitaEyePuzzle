// Masks select the letters that must obey the within-token equality rule.
// The unselected cells still participate in the flag clock.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
using U=uint32_t;
using Wide=__uint128_t;
struct Hash {
    size_t operator()(Wide k) const {
        return size_t(k)^(size_t(k>>64)*0x9E3779B97F4A7C15ULL);
    }
};
struct Query {
    string track[2]={"HAHMOVOISANOA","THISSEEMSDANGEROUS"};
    string reference;
    int which[2][26];
    int m;
    U mask;
    int w[31];
    U witness;
    unordered_set<Wide,Hash> seen;
    void init(int tag) {
        reference=tag?"HAOSE":"HAMOISNE";
        m=reference.size();
        for(int l=0;l<=1;++l) for(int x=0;x<26;++x) {
            auto k=reference.find(char(65+x));
            which[l][x]=(k==string::npos || (tag && int(k>=3)!=l))?-1:int(k);
        }
    }
    bool left(int i,int j,int prev,bool bit,Wide state,U path) {
        int p=i+j;
        if(p==31) {witness=path;return true;}
        Wide key=(state<<14)|(i<<10)|(j<<5)|(prev<<1)|bit;
        // prev uses the preceding track id. Its letter follows from i,j.
        if(!seen.insert(key).second) return false;
        for(int l=0;l<=1;++l) {
            int k=l?j:i;
            if(k==int(track[l].size())) continue;
            char c=track[l][k];
            bool b=p && !bit && track[prev][(prev?j:i)-1]==c;
            int x=which[l][c-65];
            Wide next=state;
            if(x>=0 && (mask&(1u<<x))) {
                int shift=7*(2*x+b);
                int old=(state>>shift)&127;
                if(old && old!=w[p]) continue;
                next|=Wide(w[p])<<shift;
            }
            if(left(i+1-l,j+l,l,b,next,path|(U(l)<<p))) return true;
        }
        return false;
    }
    // Backward independent replay. Each reverse step chooses a whole
    // maximal run of the same letter. Read its flags from the left.
    bool right(int i,int j,char banned,Wide state) {
        if(i+j==0) return true;
        Wide key=(state<<14)|(i<<10)|(j<<5)|(banned?banned-64:0);
        if(!seen.insert(key).second) return false;
        if(j && track[1][j-1]!=banned && extend(i,j-1,i+j,track[1][j-1],1,state)) return true;
        return i && track[0][i-1]!=banned && extend(i-1,j,i+j,track[0][i-1],0,state);
    }
    bool extend(int i,int j,int end,char c,U langs,Wide state) {
        Wide z=state;
        bool ok=true;
        for(int p=i+j;p<end;++p) {
            int l=(langs>>(p-i-j))&1;
            int x=which[l][c-65];
            if(x<0 || !(mask&(1u<<x))) continue;
            int shift=7*(2*x+(p-i-j)%2);
            int old=(z>>shift)&127;
            if(old && old!=w[p]) {ok=false;break;}
            z|=Wide(w[p])<<shift;
        }
        if(ok && right(i,j,c,z)) return true;
        if(i && track[0][i-1]==c && extend(i-1,j,end,c,langs<<1,state)) return true;
        return j && track[1][j-1]==c && extend(i,j-1,end,c,(langs<<1)+1,state);
    }
    void run(vector<array<int,31>> &rows) {
        vector<int> zero;
        for(int weight=0;weight<=m;++weight) for(mask=0;mask<(1u<<m);++mask) {
            if(__builtin_popcount(mask)!=weight) continue;
            bool skip=false;
            for(int z:zero) if((mask&z)==unsigned(z)) skip=true;
            cout<<mask;
            int hits=0;
            if(!skip) for(int k=0;k<int(rows.size());++k) {
                for(int p=0;p<31;++p) w[p]=rows[k][p]+1;
                seen.clear();
                bool yes=left(0,0,0,false,0,0);
                if(yes) {++hits;cout<<' '<<k<<' '<<witness;}
                else {
                    seen.clear();
                    assert(!right(13,18,0,0));
                }
            }
            if(!skip && !hits) zero.push_back(mask);
            cout<<'\n';
        }
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int tag,n;
    while(cin>>tag>>n){
        vector<array<int,31>> rows(n);
        for(auto &row:rows) for(int &x:row) cin>>x;
        Query q;q.init(tag);q.run(rows);
    }
}
