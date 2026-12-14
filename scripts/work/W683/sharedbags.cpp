#include "clique.h"

int initial_states(const vector<int> &binary) {
    // bits 0,1,2 correspond to neither used, A used, B used
    int states=0;
    for(int init=0;init<3;init++) {
        int now=init;
        bool valid=true;
        for(int x:binary) {
            if(now&(1<<x)) {valid=false;break;}
            now|=1<<x;
            if(now==3) now=0;
        }
        if(valid) states|=1<<init;
    }
    return states;
}

pair<int,int> delta(const vector<int> &line) {
    int t=0,a=0,b=0;
    for(int v:line) {
        t+=v?-1:1;
        a=min(t,a);
        b=max(t,b);
    }
    return {a,b};
}
void tests() {
    // Empty word and all binary sequences of lengths 1..8.
    vector<vector<int>> seq;
    for(int i=1;i<512;i++) {
        vector<int> s;
        for(int u=i;u>1;u>>=1) s.push_back(u&1);
        seq.push_back(s);
    }
    for(auto &a:seq) for(auto &b:seq) {
        auto [p,q]=delta(a);
        auto [r,s]=delta(b);
        int status=initial_states(a)&initial_states(b);
        int lo=min(p,r),hi=max(q,s);
        assert(bool(status)==(hi-lo<=2));
        assert(bool(status&1)==(lo>=-1 && hi<=1));
    }
}

using Pair=array<Graph,2>;
Pair graphs(const Packet &lines) {
    Pair linked{};
    for(int a=0;a<82;a++) for(int b=0;b<a;b++) {
        int lo=0,hi=0,avail=7;
        for(auto &line:lines) {
            int diff=0;
            vector<int> filter;
            for(int x:line) {
                if(x==a || x==b) {
                    filter.push_back(x==b);
                    diff+=(x==a?1:-1);
                    lo=min(lo,diff);
                    hi=max(hi,diff);
                }
            }
            avail&=initial_states(filter);
        }
        bool possible[2]={hi-lo<=2,lo>=-1 && hi<=1};
        assert(possible[0]==bool(avail) && possible[1]==bool(avail&1));
        for(int j:{0,1}) if(possible[j]) {
            linked[j][a]|=one(b);
            linked[j][b]|=one(a);
        }
    }
    return linked;
}

void plants() {
    mt19937 gen(68312);
    for(int i=0;i<64;i++) {
        bool fresh=i%2;
        int n=(i/2)%2?27:30;
        vector<int> order(82);
        iota(order.begin(),order.end(),0);
        shuffle(order.begin(),order.end(),gen);
        Packet pools(n);
        for(int j=0;j<82;j++) pools[j%n].push_back(order[j]);
        Packet init=pools,wires(9);
        if(!fresh) for(auto &p:init) p.resize(1+gen()%p.size());
        Mask silent=0;
        for(auto &w:wires) {
            auto current=init;
            for(auto &p:current) shuffle(p.begin(),p.end(),gen);
            for(int j=0;j<120;j++) {
                int which=gen()%n;
                auto &q=current[which];
                if(q.empty()) {
                    q=pools[which];
                    shuffle(q.begin(),q.end(),gen);
                }
                if(gen()%100<2) silent|=one(q.back());
                else w.push_back(q.back());
                q.pop_back();
            }
        }
        auto graph=graphs(wires)[fresh];
        for(auto &p:pools) for(int x:p) for(int y:p) if(x!=y && !((one(x)|one(y))&silent))
            assert(graph[x]&one(y));
        assert(sizeOf(certificate(graph)&~silent)<=n);
    }
}

int main() {
    tests();
    plants();
    string key;
    cout<<"setting,initial,compatible,lower,hidden_min37,rank_flags\n";
    while(cin>>key) {
        Packet lines(9);
        for(auto &line:lines) {
            string word;
            cin>>word;
            for(size_t i=0;i<word.size();i+=2) line.push_back(stoi(word.substr(i,2),nullptr,16));
        }
        auto graph=graphs(lines);
        for(int j:{0,1}) {
            Mask selected=certificate(graph[j]);
            int edges=0;
            for(auto a:graph[j]) edges+=sizeOf(a);
            cout<<key<<','<<(j?"fresh":"common")<<','<<edges/2<<','<<sizeOf(selected)
                <<','<<max(0,sizeOf(selected)-37)<<',';
            for(int i=0;i<82;i++) cout<<bool(selected&one(i));
            cout<<'\n';
        }
    }
}
