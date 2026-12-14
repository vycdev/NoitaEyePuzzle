// Both searches see only the equality partition. Never output a mapping.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <map>
#include <string>
#include <vector>
#include <cstdint>
using namespace std;
using Count=int64_t;
using Key=pair<int,int>;
using Hist=map<Key,Count>;
Count binom[32][32];

struct Case {
    string track[2];
    int tagged,n,w[31],freq[83]{},owner[83]{},sites[52]{},cnt[52]{},spare[32]{};
    unsigned en[83]{},fi[83]{};
    vector<int> repeat;
    int pos[31],lang[31],prev[31],last[83];
    Hist direct,reduced;
    map<Key,unsigned> examples;
    int excess=0;
    bool interesting(int cap,int ties) const {
        return cap<=2 || (!tagged && ties>=4);
    }
    void visit(int i,int j,int cap,int ties,int need,unsigned path) {
        int p=i+j;
        // A non-first occurrence can save at most one sign and
        // supply at most one bound English position in the final tally.
        // Use the packet-wide tie ceiling, since FI can arrive last.
        if((cap>2 || need>spare[p]) && (tagged || spare[0]<4)) return;
        if(p==n) {
            if(interesting(cap,ties)) {
                ++direct[{cap,ties}];
                examples.emplace(Key{cap,ties},path);
            }
            return;
        }
        int r=w[p];
        for(int l=0;l<=1;++l) {
            size_t k=l?j:i;
            if(k==track[l].size()) continue;
            int x=track[l][k]-65+tagged*l*26;
            bool first=!(en[r]+fi[r]);
            if(!first && owner[r]!=x) continue;
            int saved=0;
            if(first) { owner[r]=x; ++sites[x]; }
            else if(cnt[x]>2) { saved=1; --cnt[x]; }
            int gain=l?(fi[r]>0):(!fi[r]?en[r]:0);
            ++(l?en[r]:fi[r]);
            visit(i+1-l,j+l,max(cap,sites[x]),ties+gain,need-saved,path|(unsigned(l)<<p));
            --(l?en[r]:fi[r]);
            if(first) --sites[x];
            if(saved) ++cnt[x];
        }
    }

    // Only repeated signs matter. Choose the consumed FI count in
    // each intervening gap, multiplying by its binomial multiplicity.
    void replay(int step,int used,Count mass) {
        int from=step?repeat[step-1]+1:0;
        if(step==int(repeat.size())) {
            int remain=int(track[0].size())-used;
            if(remain<0 || remain>n-from) return;
            int dist[52];
            copy(cnt,cnt+52,dist);
            int ties=0;
            bool has[83]{};
            for(int p:repeat) {
                if(prev[p]!=-1) --dist[pos[p]];
                if(!lang[p]) has[w[p]]=true;
            }
            for(int p:repeat) ties+=lang[p] && has[w[p]];
            int cap=*max_element(dist,dist+52);
            if(interesting(cap,ties))
                reduced[{cap,ties}]+=mass*binom[n-from][remain];
            return;
        }
        int p=repeat[step],gap=p-from;
        for(int z=0;z<=gap;++z) {
            int a=used+z,b=p-a;
            if(a>int(track[0].size()) || b>int(track[1].size())) continue;
            for(int l=1;l>=0;--l) {
                size_t k=l?b:a;
                if(k>=track[l].size()) continue;
                pos[p]=track[l][k]-65+tagged*l*26;
                lang[p]=l;
                if(prev[p]>=0 && pos[p]!=pos[prev[p]]) continue;
                replay(step+1,a+(l==0),mass*binom[gap][z]);
            }
        }
    }
    void solve() {
        n=track[0].size()+track[1].size();
        for(int l:{0,1}) for(char c:track[l]) ++cnt[c-65+tagged*l*26];
        for(int x:cnt) excess+=max(0,x-2);
        fill(last,last+83,-1);
        for(int i=0;i<n;++i) {
            cin>>w[i]; ++freq[w[i]];
            prev[i]=last[w[i]]; last[w[i]]=i;
        }
        for(int i=0;i<n;++i) if(freq[w[i]]>1) repeat.push_back(i);
        for(int i=n-1;i>=0;--i) spare[i]=spare[i+1]+(prev[i]!=-1);
        visit(0,0,0,0,excess,0);
        replay(0,0,1);
        assert(direct==reduced);
        for(auto kv:direct) cout<<kv.first.first<<' '<<kv.first.second<<' '<<kv.second<<' '<<examples[kv.first]<<' ';
        cout<<'\n';
    }
};
int main(){
    for(int i=0;i<32;++i) {
        binom[i][0]=1;
        for(int j=1;j<=i;++j) binom[i][j]=binom[i-1][j-1]+binom[i-1][j];
    }
    for(;;) {
        Case t;
        if(!(cin>>t.tagged>>t.track[0]>>t.track[1])) break;
        t.solve();
    }
}
