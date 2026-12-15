// Alternate checker for large menus. Check a single translation anchor
// and cache explicit tables of allowed pairs for recurring residues.
#include <unordered_map>
struct Replay {
    using Table=array<U,30>;
    struct Pair {Table to_left,to_right;};
    struct Arc {int j;const Table* support;};
    vector<Arc> out[N];
    size_t cursor=0;
    Budget budget{};
    int m,n;
    const vector<uint16_t>& proof;
    Replay(const vector<uint16_t>& p):proof(p){}
    void init(const vector<Edge>& edges,const vector<int>& roots){
        static unordered_map<uint64_t,Pair> cache;
        if(cache.size()>100000)cache.clear();
        // Labels are only used to check that no component is anchored twice.
        int label[N];for(int i=0;i<n;i++)label[i]=i;
        for(auto edge:edges){
            int a=edge.u,b=edge.v;
            auto [i,added]=cache.try_emplace((uint64_t(m)<<32)+edge.mask);
            auto& rel=i->second;
            if(added){
                rel.to_right.fill(0);rel.to_left.fill(0);
                for(int u=0;u<m;u++)for(int v=0;v<m;v++)if((edge.mask>>((m+u-v)%m))&1){
                    rel.to_right[v]|=1u<<u;
                    rel.to_left[u]|=1u<<v;
                }
            }
            out[a].push_back({b,&rel.to_right});
            out[b].push_back({a,&rel.to_left});
            if(roots.size()>1&&label[a]!=label[b]){
                int old=label[a];
                for(int j=0;j<n;j++)if(label[j]==old)label[j]=label[b];
            }
        }
        bool used[N]{};
        for(int i:roots){
            assert(i>=0&&i<n&&!used[label[i]]);
            used[label[i]]=true;
        }
    }
    void read(Domains s,int changed=-1){
        budget.tick();
        assert(cursor<proof.size());
        int branch=int(proof[cursor++])-1;
        int q[N],a=0,b=0;
        bool seen[N]{};
        auto enqueue=[&](int i){if(!seen[i]){seen[i]=true;q[(b++)%N]=i;}};
        if(changed>=0)enqueue(changed);
        else for(int i=n-1;i>=0;i--)if(s[i]!=(1u<<m)-1)enqueue(i);
        while(a<b){
            int i=q[(a++)%N];seen[i]=false;
            int width=size_of(s[i]);
            for(auto& arc:out[i]){
                auto& table=*arc.support;
                if(width+size_of(table[0])>m)continue;
                int j=arc.j;
                U old=s[j];
                for(U k=old;k;k&=k-1)if(!(s[i]&table[low(k)]))s[j]&=~(k&-k);
                if(!s[j]){assert(branch<0);return;}
                if(old!=s[j])enqueue(j);
            }
        }
        assert(branch>=0&&branch<n&&size_of(s[branch])>=2);
        for(U k=s[branch];k;k&=k-1){
            s[branch]=k&-k;
            read(s,branch);
        }
    }
};
