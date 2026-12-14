// Minimum number of free reset tapes. Two separate enumerations. No keys.
#include "tapes.hpp"
using Graph=array<int,9>;

struct Trace {
    struct Entry {int x,lo,hi;};
    array<Entry,256> entries;
    int count=0,last=-1;
    void put(int x,bool flex) {
        if(x==last) ++entries[count-1].lo;
        else {
            if(count && !flex) entries[count-1].hi=entries[count-1].lo;
            entries[count++]={x,1,1000000};
            last=x;
        }
    }
    // 0 = compatible, 1 = lengths conflict, 2 = different run letters
    int compare(const Trace& b) const {
        int result=0;
        for(int i=0;i<min(count,b.count);i++) {
            const auto& r=entries[i];const auto& s=b.entries[i];
            if(r.x!=s.x) return 2;
            if(r.lo>s.hi || s.lo>r.hi) result=1;
        }
        return result;
    }
};

// Minimum colors via saturation order. Stop at limit + 1.
struct Color {
    Graph edge,colors{};
    int best;
    void visit(int live,int used) {
        if(used>=best) return;
        if(!live) {best=used;return;}
        int v=-1,score=-1;
        for(int candidates=live;candidates;candidates&=candidates-1) {
            int i=__builtin_ctz(candidates);
            int k=__builtin_popcount(edge[i]&live);
            for(int j=0;j<used;j++) if(edge[i]&colors[j]) k+=16;
            if(k>score) v=i,score=k;
        }
        for(int j=0;j<=used && j<best-1;j++) if(!(edge[v]&colors[j])) {
            colors[j]|=1<<v;
            visit(live^(1<<v),max(used,j+1));
            colors[j]^=1<<v;
        }
    }
    int solve(int m,int d) {
        best=d+1;
        visit((1<<m)-1,0);
        return best;
    }
};

// Independently partition the panels. The first unplaced panel must belong
// to one of the tested independent sets. Cache answers by remaining panels.
struct Blocks {
    Graph bad{};
    int memo[512]{};
    int number(int mask) {
        if(!mask) return 0;
        int& answer=memo[mask];
        if(answer) return answer;
        int v=__builtin_ctz(mask);
        if(!(bad[v]&mask)) return answer=max(1,number(mask^(1<<v)));
        int cand=mask&~(bad[v]|(1<<v));
        answer=1+number(mask^(1<<v));
        for(int t=cand;t && answer>2;t=(t-1)&cand) {
            int z=t;
            while(z && !(bad[__builtin_ctz(z)]&z)) z&=z-1;
            if(!z) answer=min(answer,1+number(mask^t^(1<<v)));
        }
        return answer;
    }
};

struct Multi {
    int m,n,p,bound,high,mode;
    bool limited=false;
    long limit,nodes=0;
    Packet rows;
    array<array<array<uint64_t,4>,9>,83> at{};
    array<Trace,9> a;
    array<Row,9> e;
    Product product;
    long widths[84][10]{},accepted[84][10]{};
    bool output;
    void init() {
        for(int i=0;i<m;i++) {
            assert(rows[i].size()<255);
            for(int j=0;j<int(rows[i].size());j++)
                at[rows[i][j]][i][j/64]|=uint64_t(1)<<(j%64);
        }
    }
    // Bitmaps for projection. Count distinct maximal prefixes directly.
    pair<int,int> fast(Group g) {
        int width=0;
        Color x;
        x.edge.fill(0);
        int maxima=0;
        bool impossible=false;
        for(int i=0;i<m;i++) {
            Trace& v=a[i];
            v.count=0;v.last=-1;
            if(has(g,p)) v.put(p,true);
            int prior=-1;
            int words=(int(rows[i].size())+63)/64;
            for(int w=0;w<words;w++) {
                uint64_t bits=0;
                for(Group t=g;t;t&=t-1) bits|=at[least(t)][i][w];
                while(bits) {
                    int j=w*64+__builtin_ctzll(bits);
                    bits&=bits-1;
                    int y=rows[i][j];
                    if(y==(j?rows[i][j-1]:p)) impossible=true;
                    v.put(y,j==prior+1);
                    prior=j;
                }
            }
            bool add=true;
            for(int j=0;j<i;j++) {
                int k=v.compare(a[j]);
                if(k) {x.edge[i]|=1<<j;x.edge[j]|=1<<i;}
                if(k!=2 && (maxima>>j&1)) {
                    if(a[j].count<v.count) maxima^=1<<j;
                    else add=false;
                }
            }
            if(add) maxima|=1<<i;
            width=__builtin_popcount(maxima);
            if(width>bound) return {bound+1,bound+1};
        }
        return {width,impossible?bound+1:x.solve(m,bound)};
    }
    // Opposite panel order, project from raw wires. Obtain a chain cover
    // greedily in nonincreasing length. Recompute all pair edges by
    // synchronized proposal products with no run-length logic.
    pair<int,int> alternate(Group g) {
        Row order;
        bool impossible=false;
        for(int i=0;i<m;i++) {
            order.push_back(i);
            Row& v=e[i];v.clear();
            auto& w=product.events[i];w.clear();
            int b=p;
            if(has(g,p)) v.push_back(p);
            for(int x:rows[i]) {
                if(has(g,x)) {
                    if(x==b) impossible=true;
                    if(v.empty()||x!=v.back()) v.push_back(x);
                    w.push_back({x,has(g,b)?b:-1});
                }
                b=x;
            }
        }
        sort(order.begin(),order.end(),[&](int i,int j){return e[i].size()>e[j].size();});
        Row tops;
        for(int i:order) {
            bool placed=false;
            for(int j:tops) if(equal(e[i].begin(),e[i].end(),e[j].begin())) {
                placed=true;
                break;
            }
            if(!placed) tops.push_back(i);
            if(int(tops.size())>bound) return {bound+1,bound+1};
        }
        if(impossible) return {int(tops.size()),bound+1};
        Blocks b;
        Product two;
        two.m=2;
        for(int i=1;i<m;i++) {
            two.events[0].swap(product.events[i]);
            for(int j=0;j<i;j++) {
                two.events[1].swap(product.events[j]);
                if(!two.check()) {b.bad[i]|=1<<j;b.bad[j]|=1<<i;}
                two.events[1].swap(product.events[j]);
            }
            two.events[0].swap(product.events[i]);
        }
        return {int(tops.size()),min(bound+1,b.number((1<<m)-1))};
    }
    bool process(Group g) {
        if(nodes==limit) {limited=true;return false;}
        ++nodes;
        auto [w,q]=mode?alternate(g):fast(g);
        if(w>bound) return false;
        int k=pop(g);
        widths[k][w]++;
        assert(q>=w);
        if(q<=bound) {
            accepted[k][q]++;
            if(output) cout<<decimal(g)<<" "<<q<<"\n";
        }
        return true;
    }
    // At a node (g,avail), each single extension by an available
    // card has already survived the prefix-chain bound.
    void grow(Group g,Group avail) {
        while(avail && !limited) {
            Group x=bit(least(avail));
            avail^=x;
            Group next=0;
            for(Group t=avail;t && !limited;t&=t-1) {
                Group y=bit(least(t));
                if(process(g|x|y)) next|=y;
            }
            if(pop(g)+2<high) grow(g|x,next);
        }
    }
    // Independently use reverse lexicographic enumeration. Recheck even
    // siblings of failed branches. Only a failed ancestor triggers pruning.
    void descend(Group g,int end) {
        for(int x=end-1;x>=0 && !limited;x--) {
            Group h=g|bit(x);
            if(process(h) && pop(h)<high) descend(h,x);
        }
    }
    void run() {
        rows.resize(m);
        for(auto& row:rows) {
            int len;cin>>len;
            row.resize(len);
            for(int& x:row) cin>>x;
        }
        init();
        if(mode) {
            reverse(rows.begin(),rows.end());
            descend(0,n);
        } else {
            Group live=0;
            for(int i=0;i<n;++i) if(process(bit(i))) live|=bit(i);
            if(high>=2) grow(0,live);
        }
        cout<<"end "<<limited<<" "<<nodes<<"\n";
        for(auto table:{widths,accepted}) {
            for(int k=1;k<=high;k++) for(int d=1;d<=bound;d++) cout<<table[k][d]<<" ";
            cout<<"\n";
        }
        cout.flush();
    }
};

int main() {
    ios::sync_with_stdio(false);
    while(1) {
        Multi c;
        if(!(cin>>c.mode>>c.n>>c.m>>c.p>>c.bound>>c.high>>c.limit>>c.output)) break;
        assert(c.m<=9 && c.n<=83 && c.high<=c.n && c.bound<=9);
        c.run();
    }
    return 0;
}
