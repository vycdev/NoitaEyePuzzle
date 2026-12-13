#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <unordered_map>
using namespace std;
using B=__uint128_t;
struct Hash{ size_t operator()(B x) const {
    return size_t(x)^(size_t(x>>64)*0x9e3779b97f4a7c15ULL);
}};
int size_of(B x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int first(B x){return (uint64_t)x?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
struct Node{
    B mask,reach;
    int live=0,one=0,two=0,left=0,right=0;
};
struct Edge{int u,v,support;};
using Index=unordered_map<B,int,Hash>;

// For each possible position of the anchor retain one added label, or
// a sentinel proving that at least two distinct additions are possible.
struct Support {
    array<unsigned char,12> left{},right{};
    static void mark(array<unsigned char,12>& a,int mask,int v){
        for(;mask;mask&=mask-1){
            auto& x=a[__builtin_ctz(mask)];
            if(!x)x=v+1;
            else if(x!=v+1)x=255;
        }
    }
    void require_distinct(Node& n,int k){
        for(int j=1;j<k-1;j++){
            if(left[j]&&left[j]!=255&&left[j]==right[j])
                n.left&=~(1<<j);
        }
    }
};

int main(int argc,char** argv){
    const bool strict=argc>1;
    int n,w,check;
    while(cin>>n>>w>>check){
        int root=0;
        B all=(B(1)<<n)-1;
        B link[83]{};
        int pos[83]{};
        for(int i=0;i<n;i++){
            string row;cin>>row;
            for(int j=0;j<n;j++)if(row[j]=='1')link[i]|=B(1)<<j;
            if(size_of(link[i])>size_of(link[root]))root=i;
        }
        if(check)for(int i=0;i<n;i++)cin>>pos[i];
        vector<Node> prev;
        if(size_of(link[root])<=2*w-1)prev.push_back({B(1)<<root,link[root],1});
        cout<<root<<" "<<prev.size();
        int attempts=0;
        for(int k=2;k<=min(12,n-2*w+1)&&!prev.empty();k++){
            vector<Node> cur;
            Index ids;
            vector<vector<int>> extensions(prev.size());
            bool cap=false;
            int lim=k+2*w-2;
            for(size_t p=0;p<prev.size()&&!cap;p++){
                auto& s=prev[p];
                for(B remain=all^s.mask;remain;remain&=remain-1){
                    int j=first(remain);
                    if(++attempts>30000000){cap=true;break;}
                    B reach=s.reach|link[j];
                    if(size_of(reach)>lim)continue;
                    B mask=s.mask|(B(1)<<j);
                    auto [it,inserted]=ids.emplace(mask,int(cur.size()));
                    if(inserted)cur.push_back({mask,reach});
                    if(cur.size()>500000){cap=true;break;}
                    auto& t=cur[it->second];
                    // Previous block can be obtained by dropping this new
                    // vertex on the left OR on the right, but not both.
                    t.two|=(t.left&s.live)|(t.right&(s.live<<1));
                    t.left|=s.live<<1;
                    t.right|=s.live;
                    extensions[p].push_back(it->second);
                }
            }
            if(cap){cout<<" -1";break;}
            for(auto& t:cur)t.live=t.two|(t.left&(1<<(k-1)))|(t.right&1);
            // Pair adjacent k-blocks over their common (k-1)-block.
            // Every pair is generated once. Storing only usable overlaps
            // keeps future passes linear in the number of such pairs.
            vector<Edge> edges;
            for(size_t p=0;p<prev.size()&&!cap;p++){
                auto& cols=extensions[p];
                for(int u:cols)for(int v:cols)if(u<v){
                    auto &s=cur[u],&t=cur[v];
                    if(!s.live||!t.live||size_of(s.reach|t.reach)>lim+1)continue;
                    int support=prev[p].live&(((s.live>>1)&t.live)|((t.live>>1)&s.live));
                    if(support)edges.push_back({u,v,support});
                }
            }
            int full=(1<<k)-1;
            for(int pass=0;pass<32;pass++){
                vector<Support> from(strict?cur.size():0);
                for(auto& s:cur){s.left=1;s.right=1<<(k-1);}
                for(auto [u,v,common]:edges){
                    auto& s=cur[u];auto& t=cur[v];
                    if(strict){
                        int a=first(t.mask&~s.mask),b=first(s.mask&~t.mask);
                        Support::mark(from[u].left,(t.live&common)<<1,a);
                        Support::mark(from[u].right,(t.live>>1)&common,a);
                        Support::mark(from[v].left,(s.live&common)<<1,b);
                        Support::mark(from[v].right,(s.live>>1)&common,b);
                    }
                    s.left|=(t.live&common)<<1;
                    t.left|=(s.live&common)<<1;
                    s.right|=(t.live>>1)&common;
                    t.right|=(s.live>>1)&common;
                }
                bool changed=false;
                for(auto& s:cur){
                    if(strict)from[&s-cur.data()].require_distinct(s,k);
                    int m=s.live&s.left&s.right;
                    changed|=s.live!=m;
                    s.live=m;
                }
                if(!changed)break;
            }
            if(check){
                // Validate all nested true windows about root in a supplied chart.
                for(int j=0;j<k;j++){
                    B mask=0;
                    for(int i=0;i<n;i++)if((pos[i]-pos[root]+j+n)%n<k)mask|=B(1)<<i;
                    assert(ids.count(mask)&&(cur[ids.at(mask)].live&(1<<j)));
                }
            }
            prev.clear();
            int have=0;
            for(auto& t:cur)if(t.live){
                prev.push_back(t);have|=t.live;
            }
            cout<<" "<<prev.size();
            if(have!=full){if(!prev.empty())cout<<" 0";break;}
        }
        cout<<endl;
    }
}
