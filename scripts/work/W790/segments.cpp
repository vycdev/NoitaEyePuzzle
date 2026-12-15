// Independent decision B. Cut each panel at the first event and at each
// divergence. Guess legal rows there. Between cuts the task is a list of
// strings of partial maps (input image -> next letter), with fixed boundary
// values. Extend each string from either end as permutation entries become known.
#include "common.h"

struct Table {
    int8_t emit[31];
    Mask pre[30]{}, letters=0, allowed=0;
};
struct Path {
    int left,right;       // intermediate tables [left,right)
    int x;                // last known output letter on the left
    int end;              // desired image on the right, or -1
    Mask tail;            // extra restriction at right-1 if inverse is ambiguous
};
struct S {
    int8_t perm[30], inv[30];
    Mask freeX,freeU;
    Path paths[18];
    int n;
    bool pending=false;
    void bind(int x,int u) {
        assert((freeX&bit(x)) && (freeU&bit(u)));
        freeX ^= bit(x); freeU ^= bit(u);
        perm[x]=u; inv[u]=x;
    }
};

struct Segments {
    Input& d;
    int A;
    Mask full;
    vector<Table> T;
    struct Cut { Mask options; int picked; };
    vector<Cut> cuts;
    struct Piece { int a,b,start,stop; };
    vector<Piece> pieces;
    int delayed=-1;
    // Each triple of consecutive ranks must have a legal middle image.
    // Compile its possibilities (in increasing image order) into a small
    // integer for each permutation entry. Wide triples can simply be skipped.
    using Word=uint16_t;
    struct Triple {Mask from,to; vector<pair<int,int>> choices;};
    vector<Word> table, work;
    int width;
    void compile() {
        vector<Triple> all;
        set<vector<int>> seen;
        for(auto& ys:d.Y) for(int t=1;t+1<int(ys.size());t++){
            vector<int> key{ys[t-1],ys[t],ys[t+1],d.K[t],d.K[t+1],int(t==1)};
            if(!seen.insert(key).second) continue;
            Triple tr{};
            for(int i=0;i<A+int(t==1);i++){
                int x=d.D[i][ys[t-1]];
                if(x>=0) tr.from|=bit(x);
            }
            for(int u=0;u<A;u++){
                if(d.D[(u+d.K[t+1])%A][ys[t+1]]>=0) tr.to|=bit(u);
                int x=d.D[(u+d.K[t])%A][ys[t]];
                if(x>=0) tr.choices.push_back({u,x});
            }
            if(tr.choices.size()<=16) all.push_back(tr);
        }
        sort(all.begin(),all.end(),[](auto& a,auto& b){return a.choices.size()<b.choices.size();});
        width=(int(all.size())+63)/64*64;
        work.resize((A+1)*width,~Word(0));
        table.resize(A*A*width,~Word(0));
        for(int i=0;i<int(all.size());i++) {
            auto &t=all[i];
            work[i]=bit(t.choices.size())-1;
            for(int x=0;x<A;x++) for(int u=0;u<A;u++){
                Word m=0;
                for(int j=0;j<int(t.choices.size());j++){
                    auto [v,y]=t.choices[j];
                    // Exists a left letter and right image respecting
                    // x->u and bijectivity for the two adjacent edges.
                    Mask left=t.from & (v==u?bit(x):~bit(x));
                    Mask right=t.to & (y==x?bit(u):~bit(u));
                    if(((left&bit(y)) && (right&bit(v))) ||
                       ((left&~bit(y)) && (right&~bit(v)))) m|=bit(j);
                }
                table[(x*A+u)*width+i]=m;
            }
        }
    }
    bool assign(S &s,int x,int u) {
        int idx=A-countbits(s.freeX);
        s.bind(x,u);
        if(!width) return true;
        Word *a=&work[width*idx];
        Word *b=a+width;
        Word *c=&table[width*(x*A+u)];
        for(int i=0;i<width;i+=64){
            Word alive=0xffff;
            for(int j=i;j<i+64;++j){
                Word z=a[j]&c[j];
                b[j]=z;
                alive=min(alive,z);
            }
            if(!alive) return false;
        }
        return true;
    }
    explicit Segments(Input& in):d(in),A(d.A),full(bit(A)-1) {}
    void build() {
        // Find cuts by comparing the unmerged strings pairwise.
        int n=d.Y.size();
        vector<map<int,int>> at(n);
        cuts.push_back({bit(A+1)-1,-1});
        for(int p=0;p<n;p++) at[p][0]=0;
        for(int p=0;p<n;p++) for(int q=p+1;q<n;q++){
            int t=0;
            while(t<(int)min(d.Y[p].size(),d.Y[q].size()) && d.Y[p][t]==d.Y[q][t]) ++t;
            if(t==0 || t==int(min(d.Y[p].size(),d.Y[q].size()))) continue;
            int id=at[p][t]?at[p][t]:at[q][t];
            if(!id){id=cuts.size();cuts.push_back({full,-1});}
            assert(!at[q][t] || at[q][t]==id);
            at[p][t]=at[q][t]=id;
        }
        if(d.first>=0) cuts[0].options &= bit(d.first);
        set<pair<int,int>> seen;
        for(int p=0;p<n;p++){
            auto &y=d.Y[p];
            for(auto it=at[p].begin();it!=at[p].end();++it) {
                int start=it->first, a=it->second;
                int stop=next(it)==at[p].end()?int(y.size()):next(it)->first;
                int b=stop==int(y.size())?-1:at[p][stop];
                if(b>=0 && !seen.emplace(a,b).second) continue;
                int j=T.size();
                for(int t=start;t<stop;t++) {
                    Table tab{};
                    for(int u=0;u<A+int(t==0);u++){
                        int x=d.D[t==0?u:(u+d.K[t])%A][y[t]];
                        tab.emit[u]=x;
                        if(x>=0){
                            tab.pre[x]|=bit(u);
                            tab.allowed|=bit(u);
                            tab.letters|=bit(x);
                        }
                    }
                    T.push_back(tab);
                }
                cuts[a].options &= T[j].allowed;
                pieces.push_back({a,b,j,int(T.size())});
            }
        }
        assert(pieces.size()<=18);
        // When the reset has just one outgoing path to the split two
        // clocks later, project out the reset until the other paths finish.
        int outgoing=0;
        for(auto& p:pieces) if(p.a==0) ++outgoing;
        if(outgoing==1 && pieces[0].b>=0 && pieces[0].stop==2 &&
                countbits(cuts[0].options)>1) delayed=pieces[0].b;
    }
    bool search(S s) {
        if((++d.nodes&1023)==0) d.check();
        for(;;) {
            Mask dx[30],du[30], fx=0,fu=0;
            int n=s.n;
            for(int i=0;i<n;){
                Path& p=s.paths[i];
                // Directly follow all assigned images.
                while(s.perm[p.x]>=0) {
                    int u=s.perm[p.x];
                    if(p.left==p.right) {
                        if(p.end>=0 && u!=p.end) return false;
                        break;
                    }
                    if(p.left+1==p.right && !(p.tail&bit(u))) return false;
                    p.x=T[p.left++].emit[u];
                    if(p.x<0) return false;
                }
                if(p.left==p.right && (p.end<0 || s.perm[p.x]>=0)) {
                    p=s.paths[--n]; continue;
                }
                // Follow known inverse values only when they leave a single input.
                while(p.end>=0 && s.inv[p.end]>=0) {
                    if(p.left==p.right) return false; // p.x unbound, end unavailable
                    Mask m=T[p.right-1].pre[s.inv[p.end]] & p.tail;
                    if(!m) return false;
                    if(!single(m)){p.tail=m;p.end=-1;break;}
                    p.end=low(m); p.right--; p.tail=full;
                }
                Mask m=p.left==p.right?bit(p.end):T[p.left].allowed;
                if(p.right==p.left+1) m&=p.tail;
                if(fx&bit(p.x)) m&=dx[p.x]; else m&=s.freeU;
                if(!m) return false;
                fx|=bit(p.x); dx[p.x]=m;
                if(p.end>=0) {
                    int u=p.end;
                    Mask l=p.left==p.right?bit(p.x):T[p.right-1].letters;
                    if(fu&bit(u)) l&=du[u]; else l&=s.freeX;
                    if(!l) return false;
                    fu|=bit(u); du[u]=l;
                }
                ++i;
            }
            s.n=n;
            if(s.pending){
                if(!n){
                    for(Mask z=cuts[0].options;z;z&=z-1){
                        cuts[0].picked=low(z);
                        S t=s;
                        t.pending=false;
                        t.paths[t.n++]={1,2,T[0].emit[low(z)],cuts[delayed].picked,full};
                        if(search(t)) return true;
                    }
                    return false;
                }
                int u=cuts[delayed].picked;
                Mask m=T[1].letters;
                if(s.inv[u]>=0) {
                    Mask pre=T[1].pre[s.inv[u]];
                    if(!pre) return false;
                    if(!single(pre)) u=-1;
                    else {u=low(pre);m=T[0].letters;}
                }
                if(u>=0) {
                    if(s.inv[u]>=0){
                        if(!(m&bit(s.inv[u]))) return false;
                    }else{
                        m&=(fu&bit(u))?du[u]:s.freeX;
                        if(!m) return false;
                        fu|=bit(u);du[u]=m;
                    }
                }
            }
            if(!n) {
                for(Mask m=s.freeX;m;m&=m-1) s.bind(low(m),low(s.freeU));
                d.row=cuts[0].picked; d.result.assign(s.perm,s.perm+A);
                return true;
            }
            int var=-1, size=32; Mask best=0;
            // Conflicts between left and right restrictions apply even on different panels.
            for(Mask f=fx;f;f&=f-1){
                int x=low(f);
                Mask m=dx[x];
                for(Mask v=fu&m;v;v&=v-1)
                    if(!(du[low(v)]&bit(x))) m ^= v&-v;
                if(!m) return false;
                if(countbits(m)<size){best=m;size=countbits(m);var=x;}
            }
            for(Mask f=fu;f;f&=f-1){
                int u=low(f);
                Mask m=du[u];
                for(Mask v=fx&m;v;v&=v-1)
                    if(!(dx[low(v)]&bit(u))) m ^= v&-v;
                if(!m) return false;
                if(countbits(m)<size){best=m;size=countbits(m);var=u+A;}
            }
            int x=var<A?var:low(best),u=var<A?low(best):var-A;
            if(size==1){if(!assign(s,x,u))return false;++d.extra;continue;}
            ++d.branches;
            d.depth=max(d.depth,A-countbits(s.freeX));
            for(Mask f=best;f;f&=f-1) {
                S sub=s;
                if(!assign(sub,var<A?var:low(f),var<A?low(f):var-A)) continue;
                if(search(sub)) return true;
            }
            ++d.conflicts;
            return false;
        }
    }
    bool enumerate(int i) {
        if(i<int(cuts.size())){
            for(Mask m=cuts[i].options;m;m&=m-1){
                cuts[i].picked=low(m);
                if(enumerate(i+1)) return true;
            }
            return false;
        }
        S s{};
        memset(s.perm,-1,sizeof(s.perm)); memset(s.inv,-1,sizeof(s.inv));
        s.freeX=s.freeU=full;
        for(auto pr:d.fixed) if(!assign(s,pr.first,pr.second))return false;
        for(auto &p:pieces) {
            if(p.a==0 && delayed>=0){s.pending=true;continue;}
            int x=T[p.start].emit[cuts[p.a].picked];
            int u=p.b<0?-1:cuts[p.b].picked;
            s.paths[s.n++]={p.start+1,p.stop,x,u,full};
        }
        return search(s);
    }
    bool solve(){
        build();
        for(auto c:cuts) if(!c.options) return false;
        compile();
        return enumerate(delayed>=0?1:0);
    }
};
int main(){return run<Segments>();}
