#include "../W683/clique.h"
#include <ctime>
#include <functional>
using Graphs=array<Graph,9>;
constexpr Mask all= (Mask(1)<<82)-1;
constexpr int MAX_NODES=20000;
struct Limit {};

struct Search {
    const Graph& conflict;
    int target,nodes=0;
    // Greedy independent sets give a transient upper bound for
    // branch pruning. No grouping is returned or used as a model.
    Mask expand(Mask available,int need) {
        if(++nodes>MAX_NODES) throw Limit{};
        int order[82],bound[82],n=0,level=0;
        for(Mask u=available;u;) {
            ++level;
            for(Mask v=u;v;) {
                int i=firstBit(v);
                order[n]=i;
                bound[n++]=level;
                u^=one(i);
                v&=~(one(i)|conflict[i]);
            }
        }
        while(n) {
            --n;
            if(bound[n]<need) return 0;
            int x=order[n];
            if(need==1) return one(x);
            available^=one(x);
            Mask v=available&conflict[x];
            if(sizeOf(v)>=need-1) {
                Mask answer=expand(v,need-1);
                if(answer) return answer|one(x);
            }
        }
        return 0;
    }

    Mask find(Mask start) {
        // Most positive decisions need only the greedy pass.
        for(int rev=0;rev<2;rev++) {
            Mask picked=0,candidate=start;
            for(int t=0;t<target;t++) {
                if(t+sizeOf(candidate)<target) break;
                int next=-1,high=-1;
                for(Mask left=candidate;left;left&=left-1) {
                    int j=firstBit(left);
                    int n=sizeOf(candidate&conflict[j]);
                    if(n>high || (rev && n==high)) {next=j;high=n;}
                }
                picked|=one(next);
                candidate&=conflict[next];
            }
            if(sizeOf(picked)==target) return picked;
        }
        return expand(start,target);
    }
};

struct PacketCheck {
    Graphs edges[2]{};
    unsigned short witness[2][82][82]{};
    long long proved=0,subsets=0,pairs=0,nodes=0;
    int capped=0;
    explicit PacketCheck(const Packet& lines) {
        for(int p=0;p<9;p++) {
            int hi[82][82]={},count[82]={};
            for(int x:lines[p]) {
                ++count[x];
                for(int y=0;y<82;y++) hi[x][y]=max(hi[x][y],count[x]-count[y]);
            }
            for(int a=0;a<82;a++) for(int b=0;b<a;b++) {
                // Binary filter and parity of repeated neighbours.
                int prev=-1,j=0;
                bool bad[2]={},diff[2]={hi[a][b]+hi[b][a]>1,max(hi[a][b],hi[b][a])>1};
                for(int x:lines[p]) if(x==a || x==b) {
                    if(prev==x) {
                        bad[0]=true;
                        if(j%2) bad[1]=true;
                    }
                    prev=x;
                    ++j;
                }
                for(int r:{0,1}) {
                    assert(diff[r]==bad[r]);
                    if(bad[r]) {
                        edges[r][p][a]|=one(b);
                        edges[r][p][b]|=one(a);
                    }
                    if(diff[r]) witness[r][a][b]|=1<<p;
                }
            }
        }
    }
    void verify(int subset,int rule,Mask found) {
        assert(sizeOf(found)==38);
        ++proved;
        while(found) {
            int b=firstBit(found);
            found&=found-1;
            for(Mask left=found;left;left&=left-1) {
                int a=firstBit(left);
                assert(witness[rule][a][b]&subset);
                ++pairs;
            }
        }
    }
    int number(int rule,clock_t start,bool &timeout) {
        // Test in lexicographic bit-mask order at each size.
        for(int n=8;n>=1;n--) {
            int visited=0,expected=1;
            for(int i=1;i<=n;i++) expected=expected*(10-i)/i;
            for(int s=1;s<511;s++) if(__builtin_popcount(s)==n) {
                if(double(clock()-start)/CLOCKS_PER_SEC>1078) {timeout=true;return n+1;}
                ++visited;
                ++subsets;
                Graph g{};
                for(int p=0;p<9;p++) if(s&(1<<p))
                    for(int i=0;i<82;i++) g[i]|=edges[rule][p][i];
                Search test{g,38};
                Mask found=0;
                try {found=test.find(all);}
                catch(Limit&) {++capped;}
                nodes+=test.nodes;
                if(!found) return n+1;
                verify(s,rule,found);
            }
            assert(visited==expected);
        }
        return 1;
    }
};

void tests() {
    // All five-vertex graphs. Union growth is verified by comparing
    // all seven nonempty subsets of three generated panels directly.
    long long checked=0;
    for(int bits=0;bits<1024;bits++) {
        Graph g[3]={};
        int j=0;
        for(int a=0;a<5;a++) for(int b=0;b<a;b++,j++)
            if(bits&(1<<j)) {g[j%3][a]|=one(b);g[j%3][b]|=one(a);}
        for(int s=1;s<8;s++) {
            Graph h{};
            for(int i=0;i<3;i++) if(s&(1<<i))
                for(int k=0;k<5;k++) h[k]|=g[i][k];
            int best=0;
            for(int m=1;m<=31;m++) {
                bool ok=true;
                for(int k=0;k<5;k++) if(m&(1<<k))
                    ok&=!(m&~(h[k]|one(k)));
                if(ok) best=max(best,__builtin_popcount(m));
            }
            for(int target=1;target<=5;target++) {
                Search test{h,target};
                assert(bool(test.find(31))==(target<=best));
                assert(bool(test.expand(31,target))==(target<=best));
                ++checked;
            }
        }
    }
    cerr<<"tests "<<checked<<endl;
}

#ifndef HIDDEN_TEST
int main() {
    auto before=clock();
    tests();
    int k=0;
    string name;
    while(cin>>name) {
        Packet data(9);
        for(auto& line:data) {
            string word;
            cin>>word;
            for(size_t j=0;j<word.size();j+=2) {
                int x=stoi(word.substr(j,2),nullptr,16);
                assert(x>=0 && x<82);
                line.push_back(x);
            }
        }
        PacketCheck p(data);
        if(name[0]=='C') {
            // Plants are labelled by groups of consecutive residue classes.
            int mode=name[1]-'0',n=stoi(name.substr(2));
            for(auto& g:p.edges[mode]) for(int i=0;i<82;i++) for(int j=i+n;j<82;j+=n)
                assert(!(g[i]&one(j)));
            continue;
        }
        bool timeout=false;
        int cycle=p.number(0,before,timeout);
        int fresh=p.number(1,before,timeout);
        cout<<name<<" "<<cycle<<" "<<fresh<<" "<<p.subsets<<" "<<p.proved<<" "<<p.pairs
            <<" "<<p.nodes<<" "<<p.capped<<" "<<timeout<<endl;
        if(++k%250==0) cerr<<k<<" "<<double(clock()-before)/CLOCKS_PER_SEC<<endl;
    }
    cerr<<"seconds "<<double(clock()-before)/CLOCKS_PER_SEC<<endl;
}
#endif
