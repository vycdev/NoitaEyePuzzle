// Nonlinear tests. A negative produces a preorder tree with one split
// coordinate per internal node. A second traversal rechecks every leaf
// directly from the path decisions, without inheriting propagated domains.
#include <cstdint>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <numeric>
using namespace std;
using Mask=unsigned __int128;
using Color=array<Mask,3>;
static Mask bit(int i){return Mask(1)<<i;}
static int countset(Mask a){return __builtin_popcountll(a)+__builtin_popcountll(a>>64);}
static int firstbit(Mask a){
    return uint64_t(a)? __builtin_ctzll(a):64+__builtin_ctzll(a>>64);
}
struct Event {int t,c,u,v;};
struct UF {
    int up[256],rank[256]={},flip[256]={};
    UF(int n){iota(up,up+n,0);}
    int find(int a){
        if(up[a]!=a){
            int p=up[a];
            up[a]=find(p);
            flip[a]^=flip[p];
        }
        return up[a];
    }
    bool link(int a,int b,int x){
        int i=find(a),j=find(b);
        int y=x^flip[a]^flip[b];
        if(i==j) return !y;
        if(rank[i]>rank[j]) swap(i,j);
        up[i]=j; flip[i]=y; rank[j]+=rank[j]==rank[i];
        return true;
    }
};
struct Tree {
    int m,arity,nt,second,limit;
    int targets[3],assigned[82],freq[82]={};
    vector<Event> events;
    vector<Mask> sets;
    vector<unsigned char> proof;
    int nodes=0,leaves=0,checked=0,depth=0,read=0;
    Tree(int size,int q,int n,int want,int cap,int length,const int* raw):
      m(size),arity(q),nt(n),second(want),limit(cap),sets(n,0){
        assert(m+nt<256 && m<=82);
        fill(assigned,assigned+m,-1);
        targets[0]=(m+2)/3;targets[1]=targets[2]=m/3;
        assert(q==2?m%2==0:m%3==1);
        for(int i=0;i<length;++i){
            Event e{raw[4*i],raw[4*i+1],raw[4*i+2],raw[4*i+3]};
            events.push_back(e);
            sets[e.t]|=bit(e.c);
            if(q==2) {freq[e.u]++;freq[e.v]++;}
            else freq[e.c]++;
        }
    }
    // UF with clock vertices. A one-bit set for each possible count of tag 1.
    bool binary(int &next){
        UF g(m+nt);
        int scores[82]={};
        for(auto e: events){
            int a=assigned[e.u],b=assigned[e.v];
            if(a==0 || b==1-second || (!second && e.u==e.v)){
                if(!g.link(e.c,m+e.t,0)) return false;
            }else if(a>=0 && b>=0){
                if(!g.link(e.c,m+e.t,1)) return false;
            }else{
                if(a<0)scores[e.u]+=b<0?1:3;
                if(b<0)scores[e.v]+=a<0?1:3;
            }
        }
        int votes[256][2]={};
        next=-1;
        for(int i=0;i<m;i++){
            int u=g.find(i);
            votes[u][g.flip[i]]++;
            if(assigned[i]<0 && (next<0 || scores[i]>scores[next])) next=i;
        }
        Mask possible=1;
        for(int i=0;i<m+nt;i++){
            auto &v=votes[i];
            if(v[0]+v[1]) possible=(possible<<v[0])|(possible<<v[1]);
        }
        return possible & bit(m/2);
    }
    // Eliminate clocks, placing edges among ranks only. BFS and scalar
    // subset sums, with the AND value computed by the local truth table.
    bool check_binary(){
        int ref[256],par[256];
        fill(ref,ref+nt,-1);
        vector<vector<pair<int,int>>> adj(m);
        for(auto e:events){
            int possible=0;
            for(int x=0;x<2;x++)for(int y=0;y<2;y++){
                if((e.u==e.v && x!=y) ||
                  (assigned[e.u]>=0 && assigned[e.u]!=x) ||
                  (assigned[e.v]>=0 && assigned[e.v]!=y)) continue;
                possible |= 1<<int(x==1 && y==second);
            }
            if(possible==3)continue;
            int value=possible-1;
            if(ref[e.t]<0) ref[e.t]=e.c,par[e.t]=value;
            else{
                int k=ref[e.t],v=value^par[e.t];
                adj[k].push_back({e.c,v});
                adj[e.c].push_back({k,v});
            }
        }
        int seen[82];
        fill(seen,seen+m,-1);
        vector<int> sums(m+1,0);
        sums[0]=1;
        for(int j=0;j<m;j++)if(seen[j]<0){
            vector<int> queue{j};
            int a=0;
            seen[j]=0;
            for(unsigned k=0;k<queue.size();k++){
                int x=queue[k];a+=seen[x];
                for(auto [y,v]:adj[x]){
                    if(seen[y]<0) seen[y]=seen[x]^v,queue.push_back(y);
                    else if((seen[y]^seen[x])!=v)return false;
                }
            }
            int b=int(queue.size())-a;
            for(int j=m;j>=0;j--)
                sums[j]=(j>=a && sums[j-a]) || (j>=b && sums[j-b]);
        }
        return sums[m/2];
    }
    bool ternary(Color &d,int &next){
        Mask universe=bit(m)-1;
        for(;;){
            if((d[0]|d[1]|d[2])!=universe)return false;
            Color old=d;
            Mask mult=(d[0]&d[1])|(d[0]&d[2])|(d[1]&d[2]);
            Color fixed;
            for(int j=0;j<3;j++){
                fixed[j]=d[j]&~mult;
                int low=countset(fixed[j]),high=countset(d[j]);
                if(low>targets[j]||high<targets[j])return false;
                if(low==targets[j])d[j]=fixed[j];
                if(high==targets[j]){
                    d[(j+1)%3]&=~d[j];d[(j+2)%3]&=~d[j];
                }
            }
            for(Mask v:sets){
                if(v&fixed[0]){
                    if(v&fixed[1])d[2]&=~v;
                    if(v&fixed[2])d[1]&=~v;
                }
                if((v&fixed[1])&&(v&fixed[2])) d[0]&=~v;
            }
            if(d==old){
                Mask two=mult&~(d[0]&d[1]&d[2]);
                Mask cand=two?two:mult;
                next=-1;
                while(cand){
                    int j=firstbit(cand);cand&=cand-1;
                    if(next<0||freq[j]>freq[next])next=j;
                }
                return true;
            }
        }
    }
    bool check_ternary(){
        // Recompute closure with a byte domain per vertex. Clock contents
        // are taken directly from the event list.
        int d[82],tags[256];
        for(int i=0;i<m;i++)d[i]=assigned[i]<0?7:1<<assigned[i];
        bool changed;
        do{
            changed=false;
            fill(tags,tags+nt,0);
            for(auto e:events) if(!(d[e.c]&(d[e.c]-1)))tags[e.t]|=d[e.c];
            for(auto e:events){
                int z=tags[e.t];
                if(z==7)return false;
                if((z&(z-1)) && (d[e.c]&~z))d[e.c]&=z,changed=true;
            }
            for(int k=0;k<3;k++){
                int f=0,opt=0,v=1<<k;
                for(int i=0;i<m;i++){
                    if(!d[i])return false;
                    f+=(d[i]==v);opt+=!!(d[i]&v);
                }
                if(f>targets[k]||opt<targets[k])return false;
                if(f==targets[k] || opt==targets[k]){
                    for(int i=0;i<m;i++)if((d[i]&v)&&d[i]!=v){
                        d[i]=(opt==targets[k])?v:d[i]^v;
                        changed=true;
                    }
                }
            }
        }while(changed);
        return true;
    }
    int solve(int level,Color d){
        if(nodes>=limit)return -1;
        nodes++;
        depth=max(depth,level);
        int j=-1;
        if(!(arity==2?binary(j):ternary(d,j))){
            proof.push_back(255);leaves++;return 0;
        }
        if(j<0){
            if(arity==3){
                for(int i=0;i<m;i++)for(int c=0;c<3;c++)
                    if(d[c]&bit(i)) assigned[i]=c;
            }
            assert(arity==2?check_binary():check_ternary());
            return 1;
        }
        proof.push_back(j);
        for(int k=0;k<arity;k++){
            assigned[j]=k;
            Color child=d;
            if(arity==3)for(int c=0;c<3;c++)if(c!=k)child[c]&=~bit(j);
            int ret=solve(level+1,child);
            if(ret)return ret;
        }
        assigned[j]=-1;
        return 0;
    }
    void verify(){
        int j=proof.at(read++);
        if(j==255){
            checked++;
            assert(!(arity==2?check_binary():check_ternary()));
            return;
        }
        assert(j<m && assigned[j]==-1);
        for(int c=0;c<arity;c++){
            assigned[j]=c;
            verify();
        }
        assigned[j]=-1;
    }
};
extern "C" int search(int m,int q,int nt,int second,int limit,int size,const int* events,
                      const int* order,int* stats){
    Tree t(m,q,nt,second,limit,size,events);
    Mask full=bit(m)-1;
    Color d{full,full,full};
    if(order){
        for(int j=0;j<m;j++){
            t.assigned[j]=order[j];
            if(q==3) for(int k=0;k<3;k++)if(k!=order[j])d[k]&=~bit(j);
        }
    }
    int result=t.solve(0,d);
    if(result==0){
        assert(!order);
        t.verify();
        assert(t.read==t.nodes && t.checked==t.leaves);
        assert((q-1)*t.nodes+1==t.leaves*q);
    }
    stats[0]=t.nodes;stats[1]=t.leaves;stats[2]=t.checked;stats[3]=t.depth;
    return result;
}
