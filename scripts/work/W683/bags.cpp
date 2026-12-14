#include "common.h"
#include <limits>

// A pair projects to binary occurrences. Test cycles, partial and fresh
// shuffled bags independently by parity, and by prefix discrepancy.
int projection(const vector<int> &a) {
    int bad=0;
    for(size_t i=1;i<a.size();i++) if(a[i]==a[i-1]) bad|=1<<((i-1)%2);
    return (bad==0) | 2*(bad!=3) | 4*((bad&1)==0);
}
int walk(const vector<int> &a) {
    int x=0,lo=0,hi=0;
    for(int v:a) {
        x+=v?1:-1;
        lo=min(lo,x);
        hi=max(hi,x);
    }
    return (hi-lo<=1) | 2*(hi-lo<=2) | 4*(hi<=1 && lo>=-1);
}

#include "clique.h"

void solve(string key,const Packet &w,int ordinary) {
    Graph graph[3]={};
    vector<int> pos[9][82];
    for(int m=0;m<9;m++) for(int j=0;j<int(w[m].size());j++) {
        assert(w[m][j]<82);
        pos[m][w[m][j]].push_back(j);
    }
    int counts[3]={};
    int cut=max(0,3-ordinary);
    for(int a=0;a<82;a++) for(int b=0;b<a;b++) {
        int ok=7;
        for(int m=0;m<9;m++) {
            // Recover each projected order by merging the occurrence lists.
            auto &aidx=pos[m][a], &bidx=pos[m][b];
            vector<int> full,sub;
            size_t i=0,j=0;
            while(i<aidx.size() || j<bidx.size()) {
                bool which=(j==bidx.size()) || (i<aidx.size() && aidx[i]<bidx[j]);
                int tick=which?aidx[i++]:bidx[j++];
                full.push_back(which);
                if(tick>=cut) sub.push_back(which);
            }
            int o=projection(full), s=projection(sub);
            assert(o==walk(full) && s==walk(sub));
            ok&=(o&4)|(s&3);
        }
        for(int u=0;u<3;u++) if(ok&(1<<u)) {
            graph[u][a]|=one(b);
            graph[u][b]|=one(a);
            counts[u]++;
        }
    }
    for(int u=0;u<3;u++) {
        Mask nodes=certificate(graph[u]);
        const char *names[]={"cycle","partial","fresh"};
        cout<<key<<','<<names[u]<<','<<counts[u]<<','<<sizeOf(nodes)<<',';
        for(int j=0;j<82;j++) cout<<bool(nodes&one(j));
        cout<<'\n';
    }
}
int main() {
    // All substrings of 7 pairs versus all binary strings through length 12.
    for(int n=0;n<=12;n++) {
        vector<int> allowed(1<<n,0);
        for(int orders=0;orders<128;orders++) {
            int bits=0;
            for(int j=0;j<7;j++) bits|=((orders>>j&1)?1:2)<<(2*j);
            for(int offset=0;offset<=1;offset++) {
                int v=(bits>>offset)&((1<<n)-1);
                allowed[v]|=2+(offset?0:4)+(orders==0 || orders==127);
            }
        }
        for(int v=0;v<(1<<n);v++) {
            vector<int> line;
            for(int i=0;i<n;i++) line.push_back((v>>i)&1);
            assert(walk(line)==allowed[v] && projection(line)==allowed[v]);
        }
    }
    string key;
    int start;
    cout<<"setting,rule,compatible,lower,certificate_in_rank_order\n";
    while(cin>>key>>start) {
        Packet lines(9);
        for(auto &v:lines) {
            string word;
            cin>>word;
            for(size_t i=0;i<word.size();i+=2) v.push_back(stoi(word.substr(i,2),nullptr,16));
        }
        solve(key,lines,start);
    }
}
