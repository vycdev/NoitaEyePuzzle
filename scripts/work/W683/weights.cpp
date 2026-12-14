// W683 E. Weighted lower bounds for the number of disjoint pools. No
// assignment variables. Integer checks after generating candidate weights.
#include "common.h"
#include <cmath>

using W = array<int,82>;
struct Limit {};
int low(Mask v) {
    return uint64_t(v) ? __builtin_ctzll(v) : 64+__builtin_ctzll(uint64_t(v>>64));
}
int weight(Mask v,const W &w) {
    int s=0;
    for(;v;v&=v-1) s+=w[low(v)];
    return s;
}

struct Requirements {
    Mask oneHigher[82]{}, ge[82]{}, impossible[82]{};
    explicit Requirements(const vector<int> &line) {
        int count[82]={};
        for(int x:line) {
            count[x]++;
            for(int y=0;y<82;y++) {
                int d=count[x]-count[y];
                if(d>=1) ge[x]|=one(y);
                if(d>=2) oneHigher[x]|=one(y);
                if(d>=3) impossible[x]|=one(y);
            }
        }
    }
    bool fits(Mask pool) const {
        Mask yes=0,no=0;
        for(Mask bits=pool;bits;bits&=bits-1) {
            int x=low(bits);
            if(impossible[x]&pool) return false;
            if(oneHigher[x]&pool) {
                no|=one(x);
                yes|=oneHigher[x]&pool;
            }
        }
        // z_y >= z_x whenever some prefix has count[x]>count[y].
        Mask left=yes;
        while(left) {
            Mask next=ge[low(left)]&pool&~yes;
            yes|=next;
            left=(left&(left-1))|next;
        }
        return !(yes&no);
    }
};

// Independently simulate every initial status for a single pool. A set
// records which members have already appeared in the current bag.
bool simulate(Mask pool,const vector<int> &line,long long &work) {
    vector<int> filtered;
    for(int x:line) if(pool&one(x)) filtered.push_back(x);
    Mask init=0;
    do {
        if(++work>10000000) throw Limit{};
        Mask used=init;
        bool legal=true;
        for(int x:filtered) {
            if(used&one(x)) {legal=false;break;}
            used|=one(x);
            if(used==pool) used=0;
        }
        if(legal) return true;
        init=(init-pool)&pool;
    } while(init && init!=pool);
    return false;
}

struct PoolSets {
    vector<Requirements> req;
    Mask edges[82]{};
    int tried=0,valid=0;
    vector<Mask> leaves;
    bool ok(Mask pool) {
        for(auto &panel:req) if(!panel.fits(pool)) return false;
        return true;
    }
    PoolSets(const Packet &w) {
        for(auto &line:w) req.emplace_back(line);
        for(int a=0;a<82;a++) for(int b=0;b<a;b++) if(ok(one(a)|one(b))) {
            edges[a]|=one(b);
            edges[b]|=one(a);
        }
    }
    void visit(Mask prefix,Mask rem) {
        bool extended=false;
        while(rem) {
            int j=low(rem);
            rem&=rem-1;
            if(++tried>5000000) throw Limit{};
            if(!ok(prefix|one(j))) continue;
            valid++;
            extended=true;
            visit(prefix|one(j),rem&edges[j]);
        }
        if(!extended && prefix) leaves.push_back(prefix);
    }
};

// Slack dictionary. Keep only the weight variables of interest after
// pivoting. No optimality claim depends on numerical precision.
W proposal(const vector<Mask> &constraints,int n,int &iterations) {
    int m=int(constraints.size());
    vector<array<double,83>> a(m+1);
    vector<int> base(m),side(n);
    for(int i=0;i<m;i++) {
        a[i][n]=1;
        base[i]=n+i;
        for(int j=0;j<n;j++) a[i][j]=(constraints[i]>>j)&1;
    }
    for(int j=0;j<n;j++) {
        side[j]=j;
        a[m][j]=1;
    }
    constexpr double eps=1e-8;
    for(;;) {
        int c=-1;
        for(int j=0;j<n;j++) if(a[m][j]>eps && (c<0 || side[j]<side[c])) c=j;
        if(c<0) break;
        if(iterations==10000) throw Limit{};
        iterations++;
        int r=-1;
        double best=1e20;
        for(int i=0;i<m;i++) if(a[i][c]>eps) {
            double ratio=a[i][n]/a[i][c];
            if(r<0 || ratio<best-eps || (abs(ratio-best)<eps && base[i]<base[r])) {
                best=ratio;
                r=i;
            }
        }
        assert(r>=0);
        swap(base[r],side[c]);
        double pivot=a[r][c];
        a[r][c]=1;
        for(int j=0;j<=n;j++) a[r][j]/=pivot;
        for(int i=0;i<=m;i++) if(i!=r && a[i][c]!=0) {
            double mult=a[i][c];
            a[i][c]=0;
            for(int j=0;j<=n;j++) a[i][j]-=mult*a[r][j];
        }
    }
    W w{};
    for(int i=0;i<m;i++) if(base[i]<n)
        w[base[i]]=int(round(min(1.,max(0.,a[i][n]))*1000000));
    return w;
}

// Reverse order. Build pair edges independently from equal-adjacency
// parity, then check every potentially overweight subset by bag simulation.
struct Verify {
    Mask pairs[82]{};
    long long work=0;
    const Packet &lines;
    Verify(const Packet &packet):lines(packet) {
        for(int a=0;a<82;a++) for(int b=0;b<a;b++) {
            bool good=true;
            for(auto &line:lines) {
                int prev=-1,k=0,bad=0;
                for(int v:line) if(v==a || v==b) {
                    if(v==prev) bad|=1<<(k%2);
                    prev=v;
                    k++;
                }
                if(bad==3) {good=false;break;}
            }
            if(good) {
                pairs[a]|=one(b);
                pairs[b]|=one(a);
            }
        }
    }
    bool bounded(Mask prev,Mask choices,const W &w,int left) {
        if(++work>10000000) throw Limit{};
        if(left<0) {
            for(auto &line:lines) if(!simulate(prev,line,work)) return true;
            return false;
        }
        if(weight(choices,w)<=left) return true;
        for(int x=81;x>=0;x--) if((choices&one(x)) && w[x]) {
            choices^=one(x);
            if(!bounded(prev|one(x),choices&pairs[x],w,left-w[x])) return false;
        }
        return true;
    }
};
void tests() {
    // All ternary words up to length 8, including incomplete refills.
    int n=1;
    long long work=0;
    for(int len=0;len<=8;len++,n*=3)
        for(int v=0;v<n;v++) {
            vector<int> word;
            for(int i=0,t=v;i<len;i++,t/=3) word.push_back(t%3);
            assert(Requirements(word).fits(7)==simulate(7,word,work));
        }
    mt19937 gen(6835);
    for(int i=0;i<200;i++) {
        int n=5+i%3,k=2+i%2,t=0;
        vector<Mask> constraints;
        for(int j=1;j<1<<n;j++) if(sizeOf(j)==k) constraints.push_back(j);
        W x=proposal(constraints,n,t);
        assert(abs(k*weight(one(n)-1,x)-n*1000000)<30);
        Packet wires;
        for(int panel=0;panel<3;panel++) {
            vector<int> chars(n),line;
            iota(chars.begin(),chars.end(),0);
            for(int j=0;j<7;j++) {
                shuffle(chars.begin(),chars.end(),gen);
                line.insert(line.end(),chars.begin(),chars.end());
            }
            line.erase(line.begin(),line.begin()+gen()%n);
            wires.push_back(line);
        }
        PoolSets families(wires);
        assert(families.ok(one(n)-1));
        Verify check(wires);
        assert(check.bounded(0,one(n)-1,x,weight(one(n)-1,x)));
        assert(!check.bounded(0,one(n)-1,x,weight(one(n)-1,x)-1));
    }
}
int main() {
    tests();
    string key;
    Mask all=one(82)-1;
    cout<<"setting,status,candidates,valid,leaves,pivots,verify,sum,M,lower,weights\n";
    while(cin>>key) {
        Packet packet(9);
        for(auto &v:packet) {
            string word;
            cin>>word;
            for(size_t i=0;i<word.size();i+=2) v.push_back(stoi(word.substr(i,2),nullptr,16));
        }
        try {
            PoolSets pool(packet);
            pool.visit(0,all);
            int pivots=0;
            W w=proposal(pool.leaves,82,pivots);
            int maxW=0;
            for(auto m:pool.leaves) maxW=max(maxW,weight(m,w));
            Verify check(packet);
            for(int i=0;i<82;i++) assert(check.pairs[i]==pool.edges[i]);
            assert(maxW>0 && check.bounded(0,all,w,maxW));
            int total=weight(all,w);
            cout<<key<<",checked,"<<pool.tried<<','<<pool.valid<<','<<pool.leaves.size()<<','
                <<pivots<<','<<check.work<<','<<total<<','<<maxW<<','<<(total+maxW-1)/maxW<<',';
            for(int i=0;i<82;i++) cout<<(i?" ":"")<<w[i];
            cout<<endl;
        } catch(Limit&) {
            cout<<key<<",UNKNOWN,,,,,,,,,"<<endl;
        }
    }
}
