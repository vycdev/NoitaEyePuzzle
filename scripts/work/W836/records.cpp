// W836. Four-link run tables over a forest of printed prefixes. Keep the
// projection to (layer value, permutation entry) of the exact records,
// then join lazily, rechecking all their defining links during search.
#include "common.h"
#include <numeric>

struct Vertex {
    int up=-1,k=-1,rank=-1;
    vector<int> out;
    Mask base=0;
    int8_t letter[31]{};
    Mask pre[30]{};
};
struct Record {
    // All completions of one injective partial map, no choices for unused letters.
    Mask used=0,images=0;
    int8_t pi[30]{};
    int row[5]{};
};
struct Task {
    int level=0,len=0;
    Mask X,U;
    int8_t p[30],q[30];
    int16_t links[1500];
};
struct Pick {
    Mask opts=0;
    int size=32, id=-1;
    void offer(int v,Mask m){
        if(countbits(m)<size){size=countbits(m);id=v;opts=m;}
    }
};
struct Records {
    Input& d;
    int A,n,width;
    Mask full;
    vector<Vertex> g;
    vector<int> heads;
    vector<Mask> memory,filt;
    vector<int8_t> chosen;
    vector<int> trail;
    Mask* dom(int lev){return memory.data()+width*lev;}
    Mask* ok(int id){return filt.data()+width*id;}
    explicit Records(Input& in):d(in),A(d.A),full(bit(A)-1){}
    uint64_t tuples=0; int runs[5]{};
    // Column [layer in run][row][x] contains u iff at least one full
    // record with that row extends to x->u. No overcount for repeated x.
    Mask project[5][31][30];
    int path[5],len;
    void enumerate(int l,Record& a){
        if(l>len){
            if((++tuples&65535)==0)d.check();
            Mask freeU=full^a.images;
            Mask one[32];
            for(int x=0;x<A;x++)one[x]=freeU;
            for(Mask f=a.used;f;f&=f-1)one[low(f)]=bit(a.pi[low(f)]);
            for(int i=0;i<=len;i++){
                Mask *dst=project[i][a.row[i]];
                for(int x=0;x<A;x++)dst[x]|=one[x];
            }
            return;
        }
        auto& e=g[path[l]];
        Mask v=e.base;
        int x=-1;
        if(l){
            x=e.letter[a.row[l-1]];
            v&=(a.used&bit(x))?bit(a.pi[x]):~a.images;
        }
        if(l && !(a.used&bit(x))){
            a.used|=bit(x);
            for(;v;v&=v-1){
                a.row[l]=a.pi[x]=low(v);a.images|=v&-v;
                enumerate(l+1,a);
                a.images^=v&-v;
            }
            a.used^=bit(x);
        }else for(;v;v&=v-1){
            a.row[l]=low(v);enumerate(l+1,a);
        }
    }
    bool runTable(int start,int child){
        path[0]=start;len=0;
        for(;;){
            path[++len]=child;
            if(len==4 || g[child].out.size()!=1)break;
            child=g[child].out.front();
        }
        ++runs[len];
        Record a{};
        for(auto [x,u]:d.fixed){
            if((a.used&bit(x))?(a.pi[x]!=u):bool(a.images&bit(u)))return false;
            a.pi[x]=u;a.used|=bit(x);a.images|=bit(u);
        }
        memset(project,0,sizeof(project));
        auto before=tuples;
        enumerate(0,a);
        if(tuples==before)return false;
        for(int i=0;i<=len;i++){
            int v=path[i];
            for(Mask r=g[v].base;r;r&=r-1){
                auto* m=project[i][low(r)];
                if(!m[0])g[v].base^=r&-r;
                for(int x=0;x<A;x++){
                    for(Mask b=full^m[x];b;b&=b-1)ok(A*x+low(b))[v]&=~(r&-r);
                }
            }
        }
        if(len==4 && g[child].out.size()==1)
            return runTable(child,g[child].out.front());
        return true;
    }
    bool build(){
        vector<map<int,int>> trie(1);
        g.emplace_back();
        for(size_t p=0;p<d.Y.size();++p){
            int i=0;
            for(size_t j=0;j<d.Y[p].size();++j){
                int y=d.Y[p][j],k=d.K[p][j];
                if(g[i].k<0)g[i].k=k;
                assert(k==g[i].k);
                if(!trie[i].count(y)){
                    int v=g.size();
                    trie[i][y]=v;
                    g.emplace_back();trie.emplace_back();
                    g[v].up=i;g[v].rank=y;
                }
                i=trie[i][y];
            }
        }
        for(int i=0;i<int(g.size());i++)if(!trie[i].empty()){
            auto& v=g[i];
            for(int a=0;a<A+int(!i);a++){
                if(!i && d.first>=0 && a!=d.first)continue;
                int r=i?(a+v.k)%A:a;
                bool valid=true;
                for(auto [y,q]:trie[i])if(d.D[r][y]<0){valid=false;break;}
                if(!valid)continue;
                v.base|=bit(a);
                for(auto [y,q]:trie[i]){
                    int x=d.D[r][y];g[q].letter[a]=x;g[q].pre[x]|=bit(a);
                }
            }
            if(!v.base)return false;
            if(v.k==A)v.up=-1;
            if(v.up>=0)g[v.up].out.push_back(i);
        }
        vector<Vertex> active;
        vector<int> num(g.size(),-1);
        for(int i=0;i<int(g.size());i++)
            if(!trie[i].empty() && (!i || g[i].up>=0 || !g[i].out.empty())){
                num[i]=active.size();active.push_back(g[i]);
                if(!i || trie[i].size()>1)heads.push_back(num[i]);
            }
        g.swap(active);
        n=g.size();assert(n<1500);
        for(auto& v:g){
            if(v.up>=0)v.up=num[v.up];
            for(int& q:v.out)q=num[q];
        }
        width=(n+15)/16*16;
        filt.resize(width*A*A,~Mask(0));memory.resize(width*(A+1),3);
        chosen.assign(n,-1);
        for(int i=0;i<n;++i)if(g[i].up<0 || g[i].out.size()!=1)
            for(int q:g[i].out)if(!runTable(i,q))return false;
        for(int i=0;i<n;i++)dom(0)[i]=g[i].base;
        return true;
    }
    // A verified conflict lists exactly the entries whose support masks
    // have empty intersection at a vertex. Eviction loses pruning only.
    struct Conflict{int len=0;int16_t id[30];};
    Conflict memo[900]{};
    int cause[30];
    void remember(int i,int level){
        Mask rem=g[i].base;
        Conflict c;
        for(int l=level-1;l>=0 && rem;--l){
            Mask kept=rem&ok(cause[l])[i];
            if(kept!=rem)c.id[c.len++]=cause[l];
            rem=kept;
        }
        assert(!rem && c.len);
        for(int j=0;j<c.len;++j)memo[c.id[j]]=c;
    }
    bool mark(Task& s,int i,int a){
        if(chosen[i]>=0)return chosen[i]==a;
        chosen[i]=a;trail.push_back(i);
        if(g[i].up>=0 && chosen[g[i].up]<0)s.links[s.len++]=i;
        for(int q:g[i].out)if(chosen[q]<0)s.links[s.len++]=q;
        assert(s.len<1500);
        return true;
    }
    bool assign(Task& s,int x,int u){
        if(s.p[x]>=0)return s.p[x]==u;
        if(s.q[u]>=0)return false;
        s.p[x]=u;s.q[u]=x;s.X^=bit(x);s.U^=bit(u);
        int id=x*A+u;
        auto& c=memo[id];
        if(c.len){
            int j=0;
            while(j<c.len && s.p[c.id[j]/A]==c.id[j]%A)j++;
            if(j==c.len){++d.extra;return false;}
        }
        cause[s.level]=id;
        Mask *a=dom(s.level++),*b=dom(s.level),*f=ok(id);
        for(int j=0;j<width;j+=16){
            Mask flags=0;
            for(int k=0;k<16;k++){
                Mask r=a[j+k],m=r&f[j+k];b[j+k]=m;
                flags|=(r!=m && single(m))?bit(k):0;
            }
            while(flags){
                int i=j+low(flags);flags&=flags-1;
                if(!b[i]){remember(i,s.level);return false;}
                if(!mark(s,i,low(b[i])))return false;
            }
        }
        return true;
    }
    static bool aug(int x,Mask* D,Mask& visited,int8_t* owner){
        for(Mask m=D[x];m&~visited;){
            int u=low(m&~visited);visited|=bit(u);
            if(owner[u]<0 || aug(owner[u],D,visited,owner)){
                owner[u]=x;return true;
            }
        }
        return false;
    }
    // Complete matching of the remaining entries. Unconstrained rows
    // may use any still unused column that admits them.
    bool extend(Task& s,Mask xs,Mask us,Mask* dx,Mask* du){
        Mask used=0,unclaimed=s.U&~us,other=s.X&~xs;
        for(Mask t=xs;t;t&=t-1){
            Mask m=dx[low(t)]&~used;
            if(m&unclaimed)m&=unclaimed;
            if(!m)goto exact;
            used|=m&-m;
        }
        for(Mask t=us&~used;t;t&=t-1){
            Mask m=du[low(t)]&other;
            if(!m)goto exact;
            other^=m&-m;
        }
        return true;
        exact:
        int8_t owner[30];memset(owner,-1,sizeof(owner));
        for(Mask t=s.X&~xs;t;t&=t-1){
            int x=low(t);dx[x]=unclaimed;
            for(Mask r=us;r;r&=r-1)if(du[low(r)]&bit(x))dx[x]|=r&-r;
        }
        for(Mask t=s.X;t;t&=t-1){
            Mask visited=0;
            if(!aug(low(t),dx,visited,owner))return false;
        }
        return true;
    }
    inline Mask letters(int i,Mask m){
        Mask z=0;
        for(;m;m&=m-1)z|=bit(g[i].letter[low(m)]);
        return z;
    }
    struct Bounds {
        Mask dx[30],du[30],xs,us;
    };
    // Trace an option along the run as long as the remaining images
    // determine it. A split is a conjunction, never a choice of one path.
    bool forward(const Task& s,const Bounds& b,Mask* z,int i,int a,int x,int u){
        for(int j:g[i].out){
            int y=g[j].letter[a];
            int t=y==x?u:s.p[y];
            Mask m=chosen[j]<0?z[j]:bit(chosen[j]);
            if(t<0){
                if(!(m&~bit(u)&((b.xs&bit(y))?b.dx[y]:s.U)))return false;
            }else if(!(m&bit(t)) || !forward(s,b,z,j,t,x,u))return false;
        }
        return true;
    }
    bool backward(const Task& s,const Bounds& b,Mask* z,int i,int a,int x,int u){
        int p=g[i].up;
        if(p<0)return true;
        Mask m=chosen[p]<0?z[p]:bit(chosen[p]);
        int y=a==u?x:s.q[a];
        if(y<0)return (letters(i,m)&~bit(x)&((b.us&bit(a))?b.du[a]:s.X))!=0;
        for(Mask f=m&g[i].pre[y];f;f&=f-1)
            if(backward(s,b,z,p,low(f),x,u))return true;
        return false;
    }
    // Every run must project to some still possible value of each required
    // image or preimage. Use the union of record projections for a domain.
    // These cuts are contextual and are never used as unconditional conflicts.
    bool join(Task& s,Mask* z,int key,Mask vals,bool& dirt){
        Mask* a[5];int n=0;
        for(;vals;vals&=vals-1)a[n++]=ok(key<A?key*A+low(vals):low(vals)*A+key-A);
        assert(n>=2 && n<=5);
        Mask* r=a[0],*t=a[1],*u=n>2?a[2]:r,*v=n>3?a[3]:r,*w=n>4?a[4]:r;
        for(int j=0;j<width;j+=16){
            Mask flags=0;
            for(int i=j;i<j+16;i++){
                Mask old=z[i],m=old&(r[i]|t[i]|u[i]|v[i]|w[i]);
                z[i]=m;
                flags|=(old!=m && single(m))?bit(i-j):0;
            }
            while(flags){
                int i=j+low(flags);flags&=flags-1;
                if(!z[i] || !mark(s,i,low(z[i])))return false;
                dirt=true;
            }
        }
        return true;
    }
    // At narrow row cuts check support in both directions up to the
    // next undecided mapping, including every constrained branch.
    bool narrow(Task& s,Bounds& b,Mask* z,bool& dirt){
        for(int j=0;j<width;j+=16){
            Mask check=0;
            for(int i=j;i<j+16;i++){
                Mask m=z[i]&(z[i]-1);
                Mask f=m&(m-1);
                check|=(m && single(f))?bit(i-j):0;
            }
            while(check){
                int i=j+low(check);check&=check-1;
                if(i>=n || chosen[i]>=0)continue;
                Mask m=z[i];
                for(Mask f=m;f;f&=f-1){
                    int a=low(f);
                    if(!forward(s,b,z,i,a,31,31) || !backward(s,b,z,i,a,31,31))m^=f&-f;
                }
                z[i]=m;
                if(single(m)){
                    if(!m || !mark(s,i,low(m)))return false;
                    dirt=true;
                }
            }
        }
        return true;
    }
    bool reduce(Task& s,Pick& pick){
        Bounds b;
        Mask applied[60]={};
        Mask local[1504];
        int lev=-1;
        auto& X=b.xs; auto& U=b.us;
        auto& dx=b.dx; auto& du=b.du;
        while(true){
            Mask* z=dom(s.level);
            if(lev>=0){
                if(lev!=s.level){
                    for(int i=0;i<width;i++){
                        Mask m=local[i]&z[i];
                        if(m!=local[i] && single(m) && (!m || !mark(s,i,low(m))))return false;
                        local[i]=m;
                    }
                    lev=s.level;
                }
                z=local;
            }
            X=U=0;
            bool again=false;
            pick=Pick{};
            for(int h=0;h<s.len;){
                int i=s.links[h],p=g[i].up;
                int a=chosen[p],u=chosen[i];
                if(a>=0){
                    int x=g[i].letter[a];
                    if(u>=0){
                        s.links[h]=s.links[--s.len];
                        if(s.p[x]<0){
                            if(!assign(s,x,u))return false;
                            again=true;break;
                        }
                        if(s.p[x]!=u)return false;
                        continue;
                    }
                    if(s.p[x]>=0){
                        if(!(z[i]&bit(s.p[x])) || !mark(s,i,s.p[x]))return false;
                        again=true;break;
                    }
                    dx[x]=z[i]&((X&bit(x))?dx[x]:s.U);
                    if(!dx[x])return false;
                    X|=bit(x);
                }else{
                    assert(u>=0);
                    if(s.q[u]>=0){
                        Mask m=z[p]&g[i].pre[s.q[u]];
                        if(!m)return false;
                        if(single(m)){
                            if(!mark(s,p,low(m)))return false;
                            again=true;break;
                        }
                        pick.offer(2*A+p,m);
                    }else{
                        du[u]=letters(i,z[p])&((U&bit(u))?du[u]:s.X);
                        if(!du[u])return false;
                        U|=bit(u);
                    }
                }
                ++h;
            }
            if(again)continue;
            for(Mask f=X;f;f&=f-1){
                int x=low(f);
                for(Mask t=dx[x]&U;t;t&=t-1)
                    if(!(du[low(t)]&bit(x)))dx[x]^=t&-t;
                if(!dx[x])return false;
                pick.offer(x,dx[x]);
            }
            for(Mask f=U;f;f&=f-1){
                int u=low(f);
                for(Mask t=du[u]&X;t;t&=t-1)
                    if(!(dx[low(t)]&bit(u)))du[u]^=t&-t;
                if(!du[u])return false;
                pick.offer(A+u,du[u]);
            }
            if(pick.size>1)for(int h=0;h<s.len;h++){
                int i=s.links[h],p=g[i].up;
                int a=chosen[p],u=chosen[i];
                if(a>=0){
                    int x=g[i].letter[a];
                    for(Mask f=dx[x];f;f&=f-1){
                        int v=low(f);
                        if(!forward(s,b,z,i,v,x,v))dx[x]^=f&-f;
                    }
                    if(!dx[x])return false;
                    pick.offer(x,dx[x]);
                }else{
                    Mask r=0,m=s.q[u]>=0?bit(s.q[u]):du[u];
                    for(Mask f=m;f;f&=f-1){
                        int x=low(f);
                        Mask v=z[p]&g[i].pre[x],keep=0;
                        for(;v;v&=v-1){
                            int e=low(v);
                            if(backward(s,b,z,p,e,x,u) &&
                               (g[p].out.size()==1 || forward(s,b,z,p,e,x,u)))keep|=v&-v;
                        }
                        if(!keep && s.q[u]<0)du[u]^=bit(x);
                        r|=keep;
                    }
                    if(!r)return false;
                    if(s.q[u]<0)pick.offer(A+u,du[u]);
                    pick.offer(2*A+p,r);
                }
                if(pick.size==1)break;
            }
            if(pick.size==1){
                if(!take(s,pick.id,low(pick.opts)))return false;
                continue;
            }
            if(pick.size<=5){
                if(lev<0){
                    memcpy(local,z,width*sizeof(Mask));
                    z=local;lev=s.level;
                }
                for(int side=0;side<2;side++)for(Mask m=side?U:X;m;m&=m-1){
                    int j=low(m),idx=j+side*A;
                    Mask vals=side?du[j]:dx[j];
                    if(countbits(vals)<=5 && applied[idx]!=vals){
                        if(!join(s,z,idx,vals,again))return false;
                        applied[idx]=vals;
                    }
                }
                if(!again && !narrow(s,b,z,again))return false;
                if(again)continue;
            }
            for(int i:heads)if(chosen[i]<0)pick.offer(2*A+i,z[i]);
            // The unstarted runs remain tables, not search variables.
            // Expose their rows by smallest domain once the active cuts finish.
            if(pick.id<0){
                for(int i=0;i<n;i++)if(chosen[i]<0)pick.offer(2*A+i,z[i]);
            }
            for(Mask t=X;t;t&=t-1){
                int x=low(t);
                for(Mask f=dx[x]&U;f;f&=f-1){
                    int u=low(f);
                    if(!(du[u]&bit(x)))dx[x]^=bit(u);
                }
                if(!dx[x])return false;
                pick.offer(x,dx[x]);
            }
            for(Mask t=U;t;t&=t-1){
                int u=low(t);
                for(Mask f=du[u]&X;f;f&=f-1){
                    int x=low(f);
                    if(!(dx[x]&bit(u)))du[u]^=bit(x);
                }
                if(!du[u])return false;
                pick.offer(A+u,du[u]);
            }
            if(pick.size==1){
                if(!take(s,pick.id,low(pick.opts)))return false;
                continue;
            }
            if(!extend(s,X,U,dx,du))return false;
            return true;
        }
    }
    bool take(Task& s,int v,int a){
        if(v< A)return assign(s,v,a);
        if(v<2*A)return assign(s,a,v-A);
        return mark(s,v-2*A,a);
    }
    bool search(Task& s){
        if((++d.nodes&127)==0)d.check();
        Pick p;
        if(!reduce(s,p)){++d.conflicts;return false;}
        d.depth=max(d.depth,s.level);
        if(p.id<0){
            assert(trail.size()==g.size());
            d.row=chosen[0];
            for(Mask t=s.X;t;t&=t-1){
                s.p[low(t)]=low(s.U);s.U&=s.U-1;
            }
            d.result.assign(s.p,s.p+A);
            return true;
        }
        const bool root=d.branches==0 && getenv("W836_STATS");
        if(root)cerr<<"root "<<p.size<<"\n";
        d.branch();
        size_t cut=trail.size();
        for(Mask f=p.opts;f;f&=f-1){
            Task c;
            c.level=s.level;c.len=s.len;c.X=s.X;c.U=s.U;
            memcpy(c.p,s.p,sizeof(s.p));memcpy(c.q,s.q,sizeof(s.q));
            memcpy(c.links,s.links,s.len*sizeof(s.links[0]));
            if(take(c,p.id,low(f)) && search(c))return true;
            while(trail.size()>cut){chosen[trail.back()]=-1;trail.pop_back();}
            if(root)cerr<<"closed "<<d.branches<<"\n";
        }
        return false;
    }
    bool solve(){
        if(!build())return false;
        Task s{};s.X=s.U=full;
        memset(s.p,-1,sizeof(s.p));memset(s.q,-1,sizeof(s.q));
        for(int i=0;i<n;i++)if(single(g[i].base))mark(s,i,low(g[i].base));
        for(auto [x,u]:d.fixed)if(!assign(s,x,u))return false;
        if(getenv("W836_STATS"))cerr<<"tables "<<tuples<<" "<<n<<" "<<runs[1]<<" "<<runs[2]<<" "<<runs[3]<<" "<<runs[4]<<"\n";
        return search(s);
    }
};
int main(){return run<Records>();}
