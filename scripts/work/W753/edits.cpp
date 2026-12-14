// W753 Follow-up 8. Marker strings with one edit per panel.
// A dilates position sets. B computes minimum edit cost with a sliding window.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
constexpr int H=140;
using Set=bitset<H>;
using Vec=array<Set,9>;
using Costs=array<uint8_t,H>;
using State=array<Costs,9>;
struct Cap{};
int n,m,k,law,calls,depth;
int len[9], z[9][H];
Set hit[9][82],finish[9];
vector<int> byCode[9][82];

void enter(int w) {
    if(calls==2000000 || (calls%1024==0 && clock()>1495.*CLOCKS_PER_SEC)) throw Cap{};
    ++calls;
    depth=max(depth,w);
}
Set advanceWord(Set p) {
    // All endpoints with 1..k letters and one marker. k a power of two.
    p<<=2;
    for(int j=1;j<k;j*=2) p |= p<<j;
    return p;
}

bool spread(const Vec &clean,const Vec &used,int w) {
    Vec end0,end1,fallback;
    int live=0;
    for(int i=0;i<m;i++) {
        if(((clean[i]|used[i])&finish[i]).any()) continue;
        end0[i]=advanceWord(clean[i]);
        Set paid=used[i];
        if(law&2) paid|=end0[i]; // insertion without consuming a common marker
        if((paid&finish[i]).any()) continue;
        end1[i]=advanceWord(paid);
        if(law&1) fallback[i]|=clean[i];
        if(law&4) fallback[i]|=end0[i];
        live|=1<<i;
    }
    if(!live) return true;
    enter(w);
    for(int b=0;b<n;b++) {
        Vec c,d;
        bool ok=true;
        for(int i=0;i<m;i++) {
            if(!(live>>i&1)) {c[i].set(len[i]);continue;}
            c[i]=end0[i]&hit[i][b];
            d[i]=(end1[i]&hit[i][b])|fallback[i];
            if(!(c[i]|d[i]).any()) {ok=false;break;}
        }
        if(ok && spread(c,d,w+1)) return true;
    }
    return false;
}

// For the e-th boundary to be marked, the preceding offset must be
// in [e-k-1,e-2]. A lower cost at a given offset always dominates.
Costs window(const Costs &in,int last) {
    int mult[3]={};
    Costs out;
    out.fill(2);
    for(int e=2;e<=last;e++) {
        ++mult[in[e-2]];
        if(e>=k+2) --mult[in[e-k-2]];
        out[e]=mult[0]?0:(mult[1]?1:2);
    }
    return out;
}
bool costs(const State &source,int w) {
    State fallback,payment;
    int active=0;
    for(int i=m-1;i>=0;i--) {
        int l=len[i];
        Costs cur=source[i];
        Costs entry=window(cur,l);
        fallback[i].fill(2);
        for(int p=0;p<=l;p++) {
            if(((law&1)&&cur[p]==0) || ((law&4)&&entry[p]==0)) fallback[i][p]=1;
            if((law&2) && entry[p]==0) cur[p]=min<uint8_t>(cur[p],1);
        }
        if(*min_element(cur.begin()+max(0,l-k),cur.begin()+l+1)<2) {
            fallback[i][l]=0;
            continue;
        }
        payment[i]=window(cur,l);
        active|=1<<i;
    }
    if(!active) return true;
    enter(w);
    for(int b=n-1;b>=0;--b) {
        State child=fallback;
        bool possible=true;
        for(int i=m-1;i>=0;--i) if(active>>i&1) {
            for(int e:byCode[i][b]) child[i][e]=min(child[i][e],payment[i][e]);
            if(*min_element(child[i].begin(),child[i].begin()+len[i]+1)==2) {
                possible=false; break;
            }
        }
        if(possible && costs(child,w+1)) return true;
    }
    return false;
}

int main(int argc,char **argv) {
    assert(argc==2);
    int route=stoi(argv[1]);
    while(cin>>n>>m>>k>>law) {
        assert(n<=82 && m<=9 && k>0 && (k&(k-1))==0);
        Vec clean,paid;
        State start;
        for(int i=0;i<m;i++) {
            for(int b=0;b<n;b++) {
                hit[i][b].reset();
                byCode[i][b].clear();
            }
            int l;
            cin>>l;
            assert(l<H);
            len[i]=l;
            for(int j=0;j<l;j++) {
                cin>>z[i][j];
                int x=z[i][j]; assert(x>=0 && x<n);
                hit[i][x].set(j+1);
                byCode[i][x].push_back(j+1);
            }
            finish[i].reset();
            for(int j=max(0,l-k);j<=l;j++) finish[i].set(j);
            clean[i].set(0);
            start[i].fill(2);
            start[i][0]=0;
        }
        for(int i=m;i<9;i++) start[i].fill(2);
        calls=depth=0;
        int ok;
        try {ok=route?costs(start,0):spread(clean,paid,0);}
        catch(Cap&) {ok=-1;}
        cout<<ok<<' '<<calls<<' '<<depth<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
        if(clock()>1495.*CLOCKS_PER_SEC) return 2;
    }
}
