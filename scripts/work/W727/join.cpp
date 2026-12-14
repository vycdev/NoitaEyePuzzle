// Product of panels, grouped by the forced later endpoint. An edge is
// used only if it holds for the whole group. Every cut represents the
// complete cartesian product of the as-yet unconstrained panels.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using B=__uint128_t;
using U=uint64_t;
B bit(int i){return B(1)<<i;}
int countBits(B x){return __builtin_popcountll(U(x))+__builtin_popcountll(U(x>>64));}
int low(B x){return U(x)?__builtin_ctzll(U(x)):64+__builtin_ctzll(U(x>>64));}
string str(B x){
    string s;
    do{s.push_back(char('0'+x%10)); x/=10;}while(x);
    reverse(s.begin(),s.end());
    return s;
}
int n,k,panels,need;
#ifdef REPLAY
// Higher non-neighbors, one row per vertex. Build a clique directly
// by adding the lowest remaining label and deleting all its non-neighbors.
struct Graph {
    B row[83]{};
    void add(int i,int j){row[i]|=bit(j);}
    bool cut(const Graph& a,const Graph& b){
        B live=bit(n)-1;
        int got=0;
        for(int i=0;i<n;++i){
            row[i]=a.row[i] & b.row[i];
            if(live&bit(i)){
                ++got;
                live &= ~row[i];
                if(got>k) return true;
            }
        }
        int remain=need;
        for(int i=n-1;i>=0 && remain>0;--i) remain-=countBits(row[i]);
        return remain>0;
    }
};
#else
// Dense triangular masks. If the cardinality relaxation doesn't decide,
// remove all lower endpoints of missing pairs (a vertex cover).
B lower[54*64];
struct Graph {
    alignas(16) U chunk[54]{};
    void add(int i,int j){
        int x=j*(j-1)/2+i;
        lower[x]=bit(i);
        chunk[x/64]|=U(1)<<(x%64);
    }
    bool cut(const Graph& a,const Graph& b){
        int pairs=0;
        for(int i=0;i<54;++i){
            chunk[i]=a.chunk[i]&b.chunk[i];
            pairs+=__builtin_popcountll(chunk[i]);
        }
        if(pairs<need) return true;
        if(pairs>135) return false;
        B gone=0;
        for(int i=0;i<54;++i)
            for(U w=chunk[i];w;w&=w-1) gone|=lower[64*i+__builtin_ctzll(w)];
        return n-countBits(gone)>k;
    }
};
#endif
struct Choice {
    Graph g;
    U multiplicity;
};
vector<Choice> groups[10];
B tail[11],cover[11],nodes[11];
U ticker=0;
double allowed=1190;

void visit(const Graph& current,int depth,B weight){
    if(depth==panels){
        cover[panels]+=weight;
        return;
    }
    if(++ticker%131072==0 && double(clock())/CLOCKS_PER_SEC>=allowed){
        cerr<<"UNKNOWN CPU"<<endl;
        exit(3);
    }
    Graph next;
    B closed=0;
    nodes[depth]+=groups[depth].size();
    for(auto& branch:groups[depth]){
        if(next.cut(current,branch.g)) closed+=branch.multiplicity;
        else visit(next,depth+1,weight*branch.multiplicity);
    }
    cover[depth]+=weight*closed*tail[depth+1];
}

int main(){
    ios::sync_with_stdio(false);
    while(cin>>allowed>>n>>k>>panels){
        assert(n>0 && n<=83 && k>0 && k<=n && panels>=1 && panels<=9);
        int q=n/k,r=n%k;
        need=k*q*(q-1)/2+r*q;
        Graph root;
        for(int i=0;i<n;++i) for(int j=i+1;j<n;++j) root.add(i,j);
        tail[panels]=1;
        cover[panels]=0;
        for(int p=0;p<panels;++p){
            int m;
            cin>>m;
            groups[p].clear();
            groups[p].resize(m);
            tail[p]=cover[p]=nodes[p]=0;
            for(auto& entry:groups[p]){
                cin>>entry.multiplicity;
                tail[p]+=entry.multiplicity;
                for(int i=0;i<n;++i){
                    U a,b;
                    cin>>a>>b;
                    B edges=B(a)+(B(b)<<64);
                    for(int j=i+1;j<n;++j)
                        if(!(edges&bit(j))) entry.g.add(i,j);
                }
            }
        }
        for(int i=panels-1;i>=0;--i) tail[i]*=tail[i+1];
        visit(root,0,1);
        B total=0;
        for(int i=0;i<=panels;++i) total+=cover[i];
        assert(total==tail[0]);
        cout<<str(total);
        for(int i=0;i<=panels;++i) cout<<" "<<str(cover[i]);
        for(int i=0;i<panels;++i) cout<<" "<<str(nodes[i]);
        cout<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
}
