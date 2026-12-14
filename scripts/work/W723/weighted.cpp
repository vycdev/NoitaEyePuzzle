// W683 E for the partial-bag cases. Frontier constraints are added lazily.
// The conclusion depends only on the integer weights and independent check.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#define main archived_weights_driver
#include "../W683/weights.cpp"
#undef main
#pragma clang diagnostic pop
#include <ctime>
#include <set>

constexpr Mask all82=(Mask(1)<<82)-1;

// Project to one pool. Try every residue of the first refill. Up to the
// first boundary, the initial bag may already be missing arbitrary rows.
bool by_offset(Mask group,const vector<int>& line) {
    int width=sizeOf(group);
    vector<int> seq;
    for(int a:line) if(one(a)&group) seq.push_back(a);
    for(int filled=0;filled<width;filled++) {
        int count=filled;
        Mask used=0;
        bool valid=true;
        for(int a:seq) {
            if(used&one(a)) {valid=false;break;}
            used|=one(a);
            if(++count==width) {count=0;used=0;}
        }
        if(valid) return true;
    }
    return false;
}

using Blocks=vector<Packet>;
bool common_offset(Mask group,const Packet& block) {
    // All panels in a block share a single initial remaining subset.
    // Every panel must finish its first bag at the same projected
    // length h, unless it ends earlier.
    int n=sizeOf(group);
    for(int h=1;h<=n;h++) {
        Mask required=0;
        bool ok=true;
        for(const auto& line:block) {
            Mask used=0;
            int k=n-h;
            bool first=true;
            for(int x:line) if(one(x)&group) {
                if(used&one(x)) {ok=false;break;}
                used|=one(x);
                if(first) required|=one(x);
                if(++k==n) {k=0;used=0;first=false;}
            }
            if(!ok || sizeOf(required)>h) {ok=false;break;}
        }
        if(ok) return true;
    }
    return false;
}

Requirements combined(const Packet& block) {
    Requirements req(block.front());
    for(size_t j=1;j<block.size();j++) {
        Requirements b(block[j]);
        for(int i=0;i<82;i++) {
            req.oneHigher[i]|=b.oneHigher[i];
            req.impossible[i]|=b.impossible[i];
            req.ge[i]|=b.ge[i];
        }
    }
    return req;
}

struct Capacity {
    Blocks shared;
    const Packet &lines;
    const W &w;
    Mask edges[82]{};
    int nodes=0;
    Capacity(const Packet& p,const W& weights):lines(p),w(weights) {
        for(int a=0;a<82;a++) if(w[a]) for(int b=0;b<a;b++) if(w[b]) {
            Mask pair=one(a)|one(b);
            bool ok=true;
            for(const auto& line:p) if(!by_offset(pair,line)) {ok=false;break;}
            if(ok) edges[a]|=one(b);
        }
    }
    bool check(Mask fixed,Mask free,int budget) {
        if(++nodes>10000000) throw Limit{};
        if(budget<0) {
            for(const auto& line:lines) if(!by_offset(fixed,line)) return true;
            for(const auto& part:shared) if(!common_offset(fixed,part)) return true;
            return false;
        }
        if(weight(free,w)<=budget) return true;
        for(int j=81;j>=0;j--) if(w[j] && (one(j)&free))
            if(!check(fixed|one(j),free&edges[j],budget-w[j])) return false;
        return true;
    }
};

void controls() {
    tests(); // W683's simulated bags and small capacity problems
    long long work=0;
    int total=0;
    for(int n:{2,3,4}) {
        for(int len=0,m=1;len<=8;len++,m*=n) {
            for(int v=0;v<m;v++) {
                vector<int> word;
                for(int j=0,x=v;j<len;j++,x/=n) word.push_back(x%n);
                Mask u=one(n)-1;
                bool b=by_offset(u,word);
                assert(b==Requirements(word).fits(u) && b==simulate(u,word,work));
                total++;
            }
        }
        Packet lines(9);
        for(int i=0;i<9;i++)
            for(int j=i%n;j<5*n;j++)
                lines[i].push_back((j/n%2)?n-1-j%n:j%n);
        W w{};
        for(int j=0;j<n;j++) w[j]=j+1;
        Capacity c(lines,w);
        assert(c.check(0,all82,n*(n+1)/2));
        assert(!c.check(0,all82,n*(n+1)/2-1));
    }
    cerr<<"control_words "<<total<<endl;
}

void solve(const string& key,const Packet& lines,const Blocks& shared={}) {
    PoolSets pools(lines);
    if(!shared.empty()) {
        for(auto& block:shared) pools.req.push_back(combined(block));
        for(int i=0;i<82;i++) for(int j=0;j<i;j++)
            if((pools.edges[i]&one(j)) && !pools.ok(one(i)|one(j))) {
                pools.edges[i]&=~one(j);
                pools.edges[j]&=~one(i);
            }
    }
    pools.visit(0,all82);
    set<Mask> active;
    for(int i=0;i<82;i++) {
        active.insert(one(i));
        for(int j=0;j<i;j++) if(pools.edges[i]&one(j)) active.insert(one(i)|one(j));
    }
    int rounds=0,pivots=0,M=0,sum=0;
    W w{};
    while(true) {
        if(++rounds>50) throw Limit{};
        int count=0;
        w=proposal(vector<Mask>(active.begin(),active.end()),82,count);
        pivots+=count;
        // A pool has a superset at a leaf: extending in increasing
        // order until stuck is enough for nonnegative weights.
        M=0;
        int worst[82]={};
        Mask add[82]={};
        for(Mask group:pools.leaves) {
            int v=weight(group,w);
            M=max(M,v);
            if(v<=1000041) continue;
            for(Mask left=group;left;left&=left-1) {
                int i=low(left);
                if(v>worst[i]) {worst[i]=v;add[i]=group;}
            }
        }
        sum=weight(all82,w);
        if(sum>37*M || M<=1000041) break;
        size_t old=active.size();
        for(Mask v:add) if(v) active.insert(v);
        if(active.size()==old) break;
    }
    assert(M>0);
    Capacity c(lines,w);
    c.shared=shared;
    assert(c.check(0,all82,M));
    cout<<key<<",checked,"<<pools.tried<<","<<pools.leaves.size()<<","<<rounds<<","<<pivots
        <<","<<c.nodes<<","<<sum<<","<<M<<","<<(sum+M-1)/M<<",";
    for(int x:w) cout<<x<<" ";
    cout<<endl;
}

#ifndef GROUP_WEIGHTS
int main() {
    auto before=clock();
    controls();
    string key;
    int n=0;
    cout<<"key,status,extensions,leaves,rounds,pivots,nodes,sum,M,lower,weights\n";
    while(cin>>key) {
        Packet lines(9);
        for(auto& line:lines) {
            string word;
            cin>>word;
            for(size_t j=0;j<word.size();j+=2) {
                int x=stoi(word.substr(j,2),nullptr,16);
                assert(x>=0 && x<82);
                line.push_back(x);
            }
        }
        if(double(clock()-before)/CLOCKS_PER_SEC>=1195) {
            cout<<key<<",timeout,,,,,,,,,"<<endl;
            continue;
        }
        try {solve(key,lines);}
        catch(Limit&) {cout<<key<<",cap,,,,,,,,,"<<endl;}
        if(++n%50==0) cerr<<n<<" "<<double(clock()-before)/CLOCKS_PER_SEC<<endl;
    }
    cerr<<"cpu_seconds "<<double(clock()-before)/CLOCKS_PER_SEC<<endl;
}
#endif
