// Lazy occupancy within a predecessor row. Literal encoder vs inverse slots.
#include "selection.h"
#include <set>

struct Key {
    int stop;
    char base,mode;
    bool stable,last;
    string op,frame;
    int start() const { return frame=="c3"?3:frame=="c16"?16:1; }
    string id() const {
        return to_string(stop)+"-"+base+"-"+mode+"-"+(stable?"erase":"pop")+
               "-"+to_string(last)+"-"+op+"-"+frame;
    }
};
using Result=pair<vector<int>,int>;
Result encode(const Key &key,const vector<int> &meta,const vector<int> &ranks,int n=83) {
    int state=234899046,clock=0;
    auto pick=[&](int size,char mode) {
        clock++;
        return alternative(schrage(state),size,mode);
    };
    vector<int> deck(n);
    iota(deck.begin(),deck.end(),0);
    for(int i=n-1;i>=n-key.stop;i--) swap(deck[i],deck[pick(i+1,'R')]);
    vector<vector<int>> seen(n,vector<int>(n-1,-1)),spare(n);
    vector<int> original=deck;
    if(key.base=='N') sort(original.begin(),original.end());
    for(int g=0;g<n;g++) for(int x:original) if(x!=g) spare[g].push_back(x);
    auto wire=meta;
    for(int r:ranks) {
        int g=wire.back();
        bool special=wire.size()==1 && (key.frame=="sent" || key.frame=="skip");
        auto &slots=special?deck:seen[g];
        auto &pool=spare[g];
        assert(r>=0 && r<int(slots.size()));
        for(int i=0;i<=r;i++) if(slots[i]<0) {
            assert(!pool.empty());
            int j=pool.size()==1 && !key.last?0:pick(int(pool.size()),key.mode);
            slots[i]=pool[j];
            if(key.stable) pool.erase(pool.begin()+j);
            else {pool[j]=pool.back();pool.pop_back();}
        }
        wire.push_back(slots[r]);
        if(special && key.frame=="skip") continue;
        if(key.op=="mix") for(int j=int(slots.size())-1;j>0;j--)
            swap(slots[j],slots[pick(j+1,key.mode)]);
        if(key.op=="move") rotate(slots.begin()+r,slots.begin()+r+1,slots.end());
        if(key.op=="swap") swap(slots[r],slots.back());
    }
    return {wire,clock};
}

struct InverseRow {
    // Slot occupied by each label, and position of each unplaced label
    // in the pool. Values equal to -1 denote absence.
    vector<int> slot,pool;
    Mask holes=0;
    int count=0;
};
Result decode(const Key &key,const vector<int> &wire,int n=83) {
    int s=234899046,t=0;
    auto take=[&](int count,char mode) {
        t++;
        return step(s,count-1,mode);
    };
    vector<int> pos(n);
    iota(pos.begin(),pos.end(),0);
    for(int top=n-1;top>=n-key.stop;top--) {
        int j=take(top+1,'R');
        for(int &v:pos) v=v==j?top:v==top?j:v;
    }
    vector<InverseRow> table(n);
    vector<int> ranks;
    for(int c=key.start();c<int(wire.size());c++) {
        int g=wire[c-1],wanted=wire[c];
        if(c==1 && (key.frame=="sent" || key.frame=="skip")) {
            ranks.push_back(pos[wanted]);
            if(key.frame=="sent" && key.op=="mix")
                for(int j=n;j>1;j--) take(j,key.mode);
            continue;
        }
        if(g==wanted) throw invalid_argument("self-loop");
        auto &row=table[g];
        if(row.slot.empty()) {
            row.slot.assign(n,-1);
            row.holes=one(n-1)-1;
            row.count=n-1;
            row.pool.resize(n);
            for(int x=0;x<n;x++) row.pool[x]=x==g?-1:
                key.base=='N'?x-(x>g):pos[x]-(pos[x]>pos[g]);
        }
        auto &slots=row.slot;
        // A known target sets a hard end position. An unseen target
        // ends the scan at its first appearance in the ascending holes.
        for(int q=0;q<n-1 && (slots[wanted]<0 || q<slots[wanted]);q++) {
            if(!(row.holes&one(q))) continue;
            int k=row.count;
            int index=(k==1 && !key.last)?0:take(k,key.mode);
            int x=int(find(row.pool.begin(),row.pool.end(),index)-row.pool.begin());
            assert(x<n);
            slots[x]=q;
            row.holes^=one(q);
            row.pool[x]=-1;
            for(int &j:row.pool) {
                if(key.stable) j-=j>index;
                else if(j==k-1) j=index;
            }
            row.count--;
        }
        int r=slots[wanted];
        assert(r>=0);
        ranks.push_back(r);
        int last=n-2;
        if(key.op=="mix") {
            Order order=identity();
            int js[83];
            for(int i=last;i>=1;i--) js[i]=take(i+1,key.mode);
            for(int i=1;i<=last;i++) swap(order[i],order[js[i]]);
            for(int &q:slots) if(q>=0) q=order[q];
        }
        if(key.op=="move") for(int &q:slots) q=q==r?last:q-(q>r);
        if(key.op=="swap") for(int &q:slots) q=q==r?last:q==last?r:q;
        row.holes=one(n-1)-1;
        for(int q:slots) if(q>=0) row.holes&=~one(q);
        assert(sizeOf(row.holes)==row.count);
    }
    return {ranks,t};
}

long long finite(const vector<Key> &menu) {
    int total=0;
    for(int n:{4,5}) for(auto k:menu) if(k.stop==9 && k.frame=="c1") {
        k.stop=n-1;
        set<vector<int>> codes;
        int cases=(n-1)*(n-1)*(n-1)*(n-1);
        for(int i=0;i<cases;i++) {
            vector<int> ranks;
            int x=i;
            for(int j=0;j<4;j++) {ranks.push_back(x%(n-1));x/=n-1;}
            auto [w,draws]=encode(k,{0},ranks,n);
            assert(codes.insert(w).second);
            assert(decode(k,w,n)==Result(ranks,draws));
            total++;
        }
    }
    return total;
}

int main() {
    vector<Key> menu;
    for(int stop:{9,82}) for(char base:{'N','D'}) for(char mode:{'R','F'})
        for(bool stable:{false,true}) for(bool last:{false,true})
            for(string op:{"keep","move","swap","mix"})
                for(string frame:{"c1","sent","c3","c16","skip"}) {
                    if(frame=="skip" && op!="mix") continue;
                    menu.push_back({stop,base,mode,stable,last,op,frame});
                }
    auto tiny=finite(menu);
    Packet texts(2);
    for(auto &text:texts) {
        int n;
        cin>>n;
        text.resize(n);
        for(int &x:text) cin>>x;
    }
    int checks=0;
    for(auto &k:menu) {
        vector<int> meta(k.start());
        iota(meta.begin(),meta.end(),0);
        for(auto &p:texts) {
            auto [w,d]=encode(k,meta,p);
            assert(decode(k,w)==Result(p,d));
            checks++;
        }
        auto cycle=meta;
        for(int x:{25,27,25,30,25,27,25,32,25,30}) cycle.push_back(x);
        auto [p,d]=decode(k,cycle);
        assert(encode(k,meta,p)==Result(cycle,d));
        checks++;
        cycle.push_back(cycle.back());
        bool rejected=false;
        try { decode(k,cycle); } catch(const invalid_argument&) { rejected=true; }
        assert(rejected);
        checks++;
    }
    Packet wires(9),reference(9);
    for(auto packet:{&wires,&reference}) for(auto &line:*packet) {
        int n;
        cin>>n;
        line.resize(n);
        for(int &v:line) cin>>v;
    }
    assert(wires==reference);
    cout<<"setting,duplicate,packet,peak,draws,E1,W1,E2,W2,E3,W3,E4,W4,E5,"
          "dE1,dW1,dE2,dW2,dE3,dW3,dE4,dW4,dE5\n";
    map<Packet,string> aliases;
    for(auto &k:menu) {
        Packet q;
        vector<int> ns;
        int peak=0;
        Mask unionSet=0;
        vector<int> sizes;
        for(int i=0;i<9;i++) {
            auto [p,d]=decode(k,wires[i]);
            vector<int> header(reference[i].begin(),reference[i].begin()+k.start());
            assert(encode(k,header,p)==Result(reference[i],d));
            ns.push_back(d-k.stop);
            q.push_back(p);
            Mask support=0;
            for(int r:p) support|=one(r);
            sizes.push_back(sizeOf(support));
            unionSet|=support;
            int hi=*max_element(p.begin(),p.end());
            peak=max(hi,peak);
            if(hi<30) {
                cerr<<"LEGAL "<<k.id()<<' '<<i;
                for(int x:p) cerr<<' '<<x;
                cerr<<'\n';
            }
        }
        auto [entry,fresh]=aliases.emplace(q,k.id());
        cout<<k.id()<<','<<(fresh?"":entry->second)<<','<<sizeOf(unionSet)<<','<<peak<<','
            <<accumulate(ns.begin(),ns.end(),0);
        for(int n:sizes) cout<<','<<n;
        for(int n:ns) cout<<','<<n;
        cout<<'\n';
    }
    cerr<<"{\"tiny\":"<<tiny<<",\"controls\":"<<checks<<",\"unique\":"<<aliases.size()<<"}\n";
}
