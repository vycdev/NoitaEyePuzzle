// Anonymous collision counts. All windows contained within a payload.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using Row=vector<int>;
using Matrix=vector<Row>;
struct Win {int p,s;const int* v;};

vector<Win> starts(int n,const Matrix& x) {
    vector<Win> w;
    for(int p=0;p<int(x.size());p++)
        for(int s=0;s+n<=int(x[p].size());s++)w.push_back({p,s,x[p].data()+s});
    return w;
}

struct Table {
    unsigned char f[64][83]={},hi[64]={};
    Table(const Row& a,const Win& x){
        for(int i=0;i<int(a.size());i++) {
            int c=a[i];
            hi[c]=max(hi[c],++f[c][x.v[i]]);
        }
    }
};

struct Hist {
    long long count[130]={};
    int best=130;
    array<int,4> first;
    void put(int cost,Win x,Win y){
        assert(cost>=0 && cost<130);
        ++count[cost];
        if(cost<best){best=cost;first={x.p,x.s,y.p,y.s};}
    }
    void dump()const{
        cout<<best;
        for(int z:first)cout<<' '<<z;
        for(int i=0;i<130;i++)if(count[i])cout<<' '<<i<<' '<<count[i];
        cout<<'\n';
    }
};

Hist multiplicities(const Row& a,const Row& b,const vector<Win>& L,const vector<Win>& R,int k) {
    vector<Table> right;
    right.reserve(R.size());
    for(auto y:R)right.emplace_back(b,y);
    Hist h;
    for(auto x:L){
        Table A(a,x);
        for(size_t j=0;j<R.size();j++){
            auto y=R[j];if(x.p==y.p)continue;
            const auto &B=right[j];
            unsigned char hi[64];
            for(int c=0;c<k;c++)hi[c]=max(A.hi[c],B.hi[c]);
            for(size_t i=0;i<a.size();i++){
                int c=a[i],r=x.v[i];
                hi[c]=max<int>(hi[c],A.f[c][r]+B.f[c][r]);
            }
            int cost=a.size()+b.size();
            for(int c=0;c<k;c++)cost-=hi[c];
            h.put(cost,x,y);
        }
    }
    return h;
}

// Independent computation. Give one free copy per token. A second or
// later free copy is justified by a clique of pairwise equal cells.
// Enumerate matching cross pairs using position postings, not a histogram.
struct Group {int c,offset,num;};
struct Side {
    int local[64]={};
    vector<Group> groups;
    vector<int> post[83];
    Side(const Row& a,const Win& w) {
        for(int i=0;i<int(a.size());i++){
            int r=w.v[i],n=1;
            for(int j:post[r])n+=a[i]==a[j];
            post[r].push_back(i);
            local[a[i]]=max(local[a[i]],n);
        }
        for(int i=0;i<int(a.size());i++){
            int n=0;
            bool first=true;
            for(int j:post[w.v[i]])if(a[i]==a[j]){n++;if(j<i)first=false;}
            if(first)groups.push_back({a[i],i,n});
        }
    }
};
Hist postings(const Row& a,const Row& b,const vector<Win>& L,const vector<Win>& R,int k) {
    Hist h;
    vector<Side> right;
    right.reserve(R.size());
    for(auto y:R)right.emplace_back(b,y);
    for(auto x:L){
        Side left(a,x);
        for(size_t j=0;j<R.size();j++){
            auto y=R[j];if(x.p==y.p)continue;
            const auto& d=right[j];
            int hi[64];
            for(int c=0;c<k;c++)hi[c]=max(left.local[c],d.local[c]);
            for(auto g:left.groups){
                int n=g.num;
                for(int l:d.post[x.v[g.offset]])n+=b[l]==g.c;
                hi[g.c]=max(hi[g.c],n);
            }
            int cost=a.size()+b.size()-k;
            for(int c=0;c<k;c++)cost-=hi[c]-1;
            h.put(cost,x,y);
        }
    }
    return h;
}
int main(int argc,char**argv){
    assert(argc==2);
    int panels;
    while(cin>>panels){
        Matrix rows(panels);
        for(auto& row:rows){int n;cin>>n;row.resize(n);for(int& z:row)cin>>z;}
        int cases;cin>>cases;
        while(cases--){
            int m,n,k;cin>>m>>n>>k;
            assert(k<64 && m+n<130);
            Row a(m),b(n);
            for(int& v:a)cin>>v;
            for(int& v:b)cin>>v;
            auto L=starts(m,rows),R=starts(n,rows);
            (string(argv[1])=="count"?multiplicities:postings)(a,b,L,R,k).dump();
        }
    }
}
