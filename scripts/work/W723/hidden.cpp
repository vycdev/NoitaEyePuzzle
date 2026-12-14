#define HIDDEN_TEST
#include "omit.cpp"
#include <map>
#include <sstream>

struct Instance {
    // [a,b] extrema of visit(a)-visit(b) over each prefix. Independent
    // check by simulating a pair with all three initial conditions.
    int high[9][82][82]{},options[9][82][82]{};
    explicit Instance(const Packet &lines) {
        for(int p=0;p<9;p++) {
            int count[82]={};
            for(int x:lines[p]) {
                ++count[x];
                for(int y=0;y<82;y++) high[p][x][y]=max(high[p][x][y],count[x]-count[y]);
            }
            for(int x=0;x<82;x++) for(int y=0;y<x;y++) {
                int state[3]={0,1,2};
                for(int r:lines[p]) if(r==x || r==y) {
                    int take=r==x?1:2;
                    for(int &v:state) if(v>=0) {
                        if(v&take) v=-1;
                        else if((v|=take)==3) v=0;
                    }
                }
                for(int j=0;j<3;j++) if(state[j]>=0) options[p][x][y]|=1<<j;
            }
        }
    }
    Graph edges(int mask) const {
        Graph g{};
        for(int x=0;x<82;x++) for(int y=0;y<x;y++) {
            int hi=0,lo=0,allowed=7;
            for(int p=0;p<9;p++) if(mask&(1<<p)) {
                hi=max(hi,high[p][x][y]);
                lo=min(lo,-high[p][y][x]);
                allowed&=options[p][x][y];
            }
            assert((hi-lo<=2)==bool(allowed));
            if(!allowed) {g[x]|=one(y);g[y]|=one(x);}
        }
        return g;
    }
};

int main() {
    string key;
    while(cin>>key) {
        Packet data(9);
        array<Mask,9> removed{};
        bool control=key[0]=='C';
        for(int p=0;p<9;p++) {
            string word;
            cin>>word;
            for(size_t j=0;j<word.size();j+=2) {
                int v=stoi(word.substr(j,2),nullptr,16);
                assert(v<166);
                if(v>=83) removed[p]|=one(v-83);
                else data[p].push_back(v);
            }
        }
        Instance obs(data);
        if(control) {
            int n=stoi(key.substr(1));
            for(int s=1;s<=511;s+=17) {
                Mask gone=0;
                for(int i=0;i<9;i++) if(s&(1<<i)) gone|=removed[i];
                auto g=obs.edges(s);
                for(int a=0;a<82;a++) for(int b=a+n;b<82;b+=n)
                    if(!(gone&(one(a)|one(b)))) assert(!(g[a]&one(b)));
                Mask sample=certificate([&]{
                    Graph near{};
                    for(int i=0;i<82;i++) near[i]=all&~(g[i]|one(i));
                    return near;
                }());
                assert(sizeOf(sample&~gone)<=n);
            }
            continue;
        }
        int tries=0,nodes=0,caps=0,mask=0;
        Mask proof=0;
        for(int k=9;k>0 && !proof;k--) for(int s=1;s<=511;s++) if(__builtin_popcount(s)==k) {
            ++tries;
            Graph g=obs.edges(s);
            Search q{g,38+3*k};
            try {proof=q.find(all);}
            catch(Limit&) {++caps;}
            nodes+=q.nodes;
            if(proof) {
                assert(sizeOf(proof)==38+3*k);
                for(int i=0;i<82;i++) if(proof&one(i))
                    assert((proof&~g[i])==one(i));
                mask=s;
                break;
            }
        }
        cout<<key<<" "<<tries<<" "<<nodes<<" "<<caps<<" "<<mask<<" "<<uint64_t(proof>>64)<<" "<<uint64_t(proof)<<endl;
    }
}
