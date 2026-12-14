#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Mask=__uint128_t;
constexpr int H=65536, P=2147483647;
Mask bit(int i){return Mask(1)<<i;}
int sizeOf(Mask v) {return __builtin_popcountll(v>>64)+__builtin_popcountll(v);}
using Frontier=vector<vector<Mask>>;

// Eliminate supersets as soon as an incoming edge is extended. Every
// extension moves to a strictly larger distance, so later deletions cannot
// invalidate the source of an already emitted edge.
void insert_minimal(vector<Mask>& f,Mask v) {
    for(Mask a:f) if(!(a&~v)) return;
    f.erase(remove_if(f.begin(),f.end(),[&](Mask a){return !(v&~a);}),f.end());
    f.push_back(v);
}

int solve(const vector<int>& r,int n,int c,bool report) {
    int h=int(r.size())-1;
    vector<vector<int>> inbound(h+1);
    for(int u=1;u<=h;u++) if(r[u] && n-r[u]<=u)
        inbound[u-n+r[u]].push_back(u);
    Frontier frontier(h+1);
    if(r[c]) frontier[c].push_back(bit(r[c]));
    int count=0,last=0;
    for(int d=c;d<=h;d++) {
        if(frontier[d].empty()) continue;
        last=d;
        count+=int(frontier[d].size());
        if(count>5000000) {
            cout<<"cap "<<c<<" "<<d<<" "<<count<<endl;
            return -1;
        }
        for(Mask a:frontier[d]) {
            if(report) cout<<c<<" "<<d<<" "<<uint64_t(a>>64)<<" "<<uint64_t(a)<<"\n";
            int u=d+c;
            if(u<=h && !(a&bit(r[u])))
                insert_minimal(frontier[u],r[u]?a|bit(r[u]):a);
            for(int v:inbound[d]) if(!(a&bit(r[v])))
                insert_minimal(frontier[v],a);
        }
        vector<Mask>().swap(frontier[d]);
    }
    if(report) cerr<<c<<" "<<count<<" "<<last<<endl;
    return last;
}

int main() {
    int tests=0;
    for(int n:{3,4}) {
        int len=n==3?8:6,m=1;
        for(int i=0;i<len;i++) m*=n;
        vector<int> r(len+1);
        for(int k=0;k<m;k++) {
            for(int d=1,v=k;d<=len;d++,v/=n) r[d]=v%n;
            for(int c:{n-1,n}) {
                int best=0;
                for(int start=1;start<=len;start++) for(int set=0;set<(1<<(n-1));set++) {
                    int d=start;
                    Mask used=2*set;
                    while(d>0) {
                        int v=r[d];
                        if(used&bit(v)) d-=n-v;
                        else {
                            d-=c;
                            if(v) {
                                used|=bit(v);
                                if(!d && sizeOf(used)==n-1) best=start;
                            }
                        }
                    }
                }
                assert(best==solve(r,n,c,false));
                tests++;
            }
        }
    }
    cerr<<"tiny "<<tests<<endl;
    int x;
    cin>>x;
    vector<int> tape(H+1),r(H+1);
    for(int j=1;j<=H;j++) tape[j]=x=int(int64_t(x)*16807%P);
    assert(x==234899046);
    for(int d=1;d<=H;d++) {
        int card[83]={};card[0]=1;
        for(int j=1;j<=82 && j<=d;j++) {
            int i=83-j;
            int k=int((int64_t(i)*tape[H-d+j]+P/2)/P);
            swap(card[i],card[k]);
        }
        r[d]=int(find(card,card+83,1)-card);
    }
    for(int c:{82,83}) solve(r,83,c,true);
}
