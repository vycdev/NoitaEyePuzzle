#include "graphs.hpp"
#include <map>

// Restricted growth strings enumerate unlabeled partitions exactly once.
vector<List> families;
void visit(List &v,int i){
    if(i==9){families.push_back(v);return;}
    int n=v.size();
    for(int k=0;k<=n;k++){
        if(k==n)v.push_back(0);
        v[k]|=1<<i;
        visit(v,i+1);
        v[k]^=1<<i;
        if(k==n)v.pop_back();
    }
}

struct Row {int y,h,s,panel;};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    List parts;visit(parts,0);
    assert(families.size()==21147);
    int p,n,L,mode,q,count,k;
    while(cin>>p>>n>>L>>mode>>q>>count>>k){
        List widths(k);
        for(int& v:widths)cin>>v;
        assert(L<63 && n<=82);
        vector<vector<Row>> by(n);
        for(int j=0;j<count;j++){
            Row v;
            cin>>v.y>>v.h>>v.s>>v.panel;
            by[v.y].push_back(v);
        }
        // Two independent constructions at the subset level.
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
        for(int y=0;y<n;y++){
            // Bucket by remainder. Build subset extrema incrementally
            // within each bucket, then rule out all separated bin pairs.
            map<int,vector<Row>> buckets;
            for(auto v:by[y])buckets[v.h%q].push_back(v);
            U bad[512]{};
            for(auto &bucket:buckets){
                if(bucket.second.size()<2)continue;
                int lo[512],hi[512]{};
                fill_n(lo,512,p);
                for(auto v:bucket.second){
                    int j=1<<v.panel;
                    lo[j]=min(lo[j],v.s);hi[j]=max(hi[j],v.s);
                }
                map<pair<int,int>,U> memo;
                for(int mask=1;mask<512;mask++){
                    int t=mask&(mask-1),u=mask^t;
                    lo[mask]=min(lo[t],lo[u]);hi[mask]=max(hi[t],hi[u]);
                    if(hi[mask]<=lo[mask])continue;
                    auto key=make_pair(lo[mask],hi[mask]);
                    if(!memo.count(key)){
                        U b=0;
                        for(int m=2;m<=L;m++){
                            auto digit=[&](int v){return (2*U(v)*(m-mode)+U(p)*mode)/(2*U(p));};
                            if(digit(lo[mask])!=digit(hi[mask]))b|=U(1)<<(m-1);
                        }
                        memo[key]=b;
                    }
                    bad[mask]|=memo[key];
                }
            }
            for(int i=0;i<512;i++)assert(bad[i]==internal[i][y]);
        }
        for(auto &parts:families){
            int freq[83]{};
            for(int y=0;y<n;y++){
                U avail=(U(1)<<L)-1;
                for(int j:parts)avail&=~internal[j][y];
                ++freq[64-__builtin_clzll(avail)];
            }
            int lo=0,free=0;
            for(int j=1;j<=L;j++)if(freq[j]){
                int need=max(0,freq[j]-free);
                int extra=(need+j-1)/j;
                lo+=extra;free+=extra*j-freq[j];
            }
            // In sorted order every additional rank can start a new
            // block or use a slot. The longest prefix after h blocks is
            // obtained by taking the longest legal next block.
            int reach=0,steps=0,consumed=0;
            for(int m=1;m<=L;m++){
                consumed+=freq[m];
                while(reach<consumed){reach+=m;steps++;}
            }
            assert(steps==lo);
            cout<<lo<<' ';
        }
        cout<<'\n';
    }
}
