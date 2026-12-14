// Shared flagged letters, arbitrary gaps and arbitrary clock. Select
// repeated-cell tuples, checking path feasibility in a flag-constrained DAG.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
#include <string>
using namespace std;
using U=uint32_t;
using I=int64_t;
struct Edge { int from,to,id; };
struct Lattice {
    string track[2],text;
    int a,b,n,final[2],nodes;
    U flags;
    vector<Edge> edges;
    vector<vector<int>> group;
    int base(int i,int j,int l) const { return (i*(b+1)+j)*2+l; }
    void make(U mask) {
        flags=mask;
        a=track[0].size(); b=track[1].size();
        n=a+b; text=track[0]+track[1];
        assert(n<=31 && 2*(a+1)*(b+1)<640);
        final[0]=base(a,b,0);final[1]=base(a,b,1);nodes=final[1]+1;
        map<int,vector<int>> cls;
        for(int p=0;p<n;++p) cls[text[p]+128*((flags>>p)&1)].push_back(p);
        for(auto kv:cls) if(kv.second.size()>1) group.push_back(kv.second);
        bool reach[640]{},end[640]{};
        reach[0]=true;
        vector<Edge> all;
        for(int i=0;i<=a;++i) for(int j=0;j<=b;++j)
            for(int last=0;last<=1;++last) {
                int prev=base(i,j,last);
                if(!reach[prev]) continue;
                int h=last?a+j-1:i-1;
                for(int l=0;l<=1;++l) {
                    if((l?j:i)==(l?b:a)) continue;
                    int p=l?a+j:i;
                    bool flag=i+j && text[p]==text[h] && !((flags>>h)&1);
                    if(flag!=bool((flags>>p)&1)) continue;
                    int to=base(i+1-l,j+l,l);
                    all.push_back({prev,to,p});
                    reach[to]=true;
                }
            }
        end[final[0]]=end[final[1]]=true;
        for(auto it=all.rbegin();it!=all.rend();++it) if(end[it->to]) {
            end[it->from]=true;
            edges.push_back(*it);
        }
        reverse(edges.begin(),edges.end());
        assert(end[0]);
    }
};
using Assignment=array<int,31>;
struct Search {
    const Lattice &g;
    int m;
    int w[161]{};
    vector<int> at[83];
    Assignment fixed{};
    bool occupied[161]{};
    struct Choice { vector<int> id; vector<vector<int>> tuples; };
    vector<Choice> order;
    I tested=0,passed=0;
    explicit Search(const Lattice &lat):g(lat){}
    bool feasible() {
        // At fixed consumed counts and previous track, an earlier
        // feasible ending dominates every later one.
        int d[640];
        fill(d,d+g.nodes,500);
        d[0]=0;
        for(auto e:g.edges) if(d[e.from]<m) {
            int p=fixed[e.id];
            if(p && p<=d[e.from]) continue;
            d[e.to]=min(d[e.to],p?p:d[e.from]+1);
        }
        return min(d[g.final[0]],d[g.final[1]])<=m;
    }
    void make(Choice &c,const vector<int> &sites,vector<int> &picked) {
        int k=picked.size();
        if(k==int(c.id.size())) {c.tuples.push_back(picked);return;}
        int h=c.id[k],idx=h<g.a?h:h-g.a;
        for(int p:sites) {
            if(p<=idx || p+(h<g.a?g.a:g.n)-1-h>m) continue;
            if(k && (h<g.a)==(c.id[k-1]<g.a) && p-picked.back()<h-c.id[k-1]) continue;
            if(find(picked.begin(),picked.end(),p)!=picked.end()) continue;
            picked.push_back(p);
            make(c,sites,picked);
            picked.pop_back();
        }
    }
    void visit(int i) {
        if(i==int(order.size())) {
            ++passed;
            cout<<'A'<<' '<<g.flags;
            for(int k=0;k<g.n;++k) cout<<' '<<fixed[k];
            cout<<'\n';
            return;
        }
        const auto &c=order[i];
        for(auto &t:c.tuples) {
            bool ok=true;
            for(int p:t) if(occupied[p]) {ok=false; break;}
            if(!ok) continue;
            for(size_t j=0;j<t.size();++j) {
                fixed[c.id[j]]=t[j];occupied[t[j]]=true;
            }
            ++tested;
            if(feasible()) visit(i+1);
            for(size_t j=0;j<t.size();++j) {
                fixed[c.id[j]]=0;occupied[t[j]]=false;
            }
        }
    }
    void solve(const vector<int> &v) {
        m=v.size();
        for(int i=1;i<=m;++i) {w[i]=v[i-1];at[w[i]].push_back(i);}
        for(auto &id:g.group) {
            Choice c{id,{}};
            vector<int> picked;
            for(auto &sites:at) if(sites.size()>=id.size()) make(c,sites,picked);
            if(c.tuples.empty()) return;
            order.push_back(std::move(c));
        }
        sort(order.begin(),order.end(),[](auto &x,auto &y){return x.tuples.size()<y.tuples.size();});
        visit(0);
    }
};
void count(const string &x,const string &y,size_t a,size_t b,char prev,bool bit,U f,map<U,I> &out) {
    if(a==x.size() && b==y.size()) { ++out[f]; return; }
    if(a<x.size()) {
        bool flag=prev==x[a] && !bit;
        count(x,y,a+1,b,x[a],flag,f|(U(flag)<<a),out);
    }
    if(b<y.size()) {
        bool flag=prev==y[b] && !bit;
        count(x,y,a,b+1,y[b],flag,f|(U(flag)<<(x.size()+b)),out);
    }
}
int main() {
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string x,y; int m,k;
    while(cin>>x>>y>>m>>k) {
        if(m==0) {
            map<U,I> all;
            count(x,y,0,0,0,false,0,all);
            for(auto kv:all) cout<<kv.first<<' '<<kv.second<<'\n';
            continue;
        }
        vector<int> v(m);
        for(int &r:v) cin>>r;
        for(int i=0;i<k;++i) {
            U flags;cin>>flags;
            Lattice g;g.track[0]=x;g.track[1]=y;g.make(flags);
            Search s(g);s.solve(v);
            cout<<"T "<<flags<<' '<<s.tested<<' '<<s.passed<<'\n';
        }
    }
}
