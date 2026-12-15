// Arbitrary additive shift for each distinct completed-word history.
// Group by identical z prefixes. No history tree or shift choices are exported.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <string>
#include <utility>
#include <vector>
using namespace std;

using Bits=unsigned __int128;
using Row=vector<int>;
using Key=pair<int,int>; // (panel mask, offset)
constexpr unsigned LIMIT=2000000;
int weight(Bits x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
double cpu(){return double(clock())/CLOCKS_PER_SEC;}

struct Cap{};
struct Edge {Bits mask=0; int m=0,child[9];};
struct Node {vector<Edge> edges; Key key;};
struct Live {int m=0,v[9];};
struct Decision {
    int route, n, longest, capacity;
    bool empty, drop;
    double deadline;
    vector<Row> rows;
    map<Key,int> ids;
    vector<Node> nodes;
    unsigned branches=0, visited=0, maxdepth=0;
    int index(Key key) {
        auto [p,added]=ids.emplace(key,nodes.size());
        if(added) {Node q; q.key=key;nodes.push_back(q);}
        return p->second;
    }
    void add(int id,Bits mask,const vector<Key> &parts) {
        Edge edge{};
        if(weight(mask)>capacity) return;
        for(Key key:parts) if(!drop || __builtin_popcount(key.first)>1)
            edge.child[edge.m++]=index(key);
        sort(edge.child,edge.child+edge.m);
        edge.mask=mask;
        auto &list=nodes[id].edges;
        for(const auto &q:list) {
            if(q.m==edge.m && (q.mask&mask)==q.mask &&
               equal(q.child,q.child+q.m,edge.child)) return;
        }
        list.push_back(edge);
    }
    void first(int id) {
        int set=nodes[id].key.first, p=nodes[id].key.second;
        for(int b=0;b<n;b++) {
            map<Row,int> labels;
            Bits u=0;
            bool ok=true;
            for(int live=set;live;live&=live-1) {
                int i=__builtin_ctz(live);
                const Row &v=rows[i];
                auto hit=find(v.begin()+p,v.end(),b);
                int len=hit-(v.begin()+p);
                if((!empty && len<1) || len>longest){ok=false;break;}
                for(int t=p;t<p+len;t++) u|=Bits(1)<<((v[t]+n-b)%n);
                if(hit!=v.end() && hit+1!=v.end()) {
                    Row word(v.begin()+p,hit);
                    labels[word]|=1<<i;
                }
            }
            if(!ok) continue;
            vector<Key> parts;
            for(auto &q:labels) parts.emplace_back(q.second,p+int(q.first.size())+1);
            add(id,u,parts);
        }
    }
    // Build the other partition by comparing full prefixes up to and
    // including the delimiter. Iterate possible endpoints instead of digits.
    void ends(int id) {
        int set=nodes[id].key.first, p=nodes[id].key.second;
        int anchor=31-__builtin_clz(set);
        const auto &v=rows[anchor];
        bool seen[82]={};
        seen[v[p]]=true;
        auto visit=[&](int digit){
            Bits u=0;
            vector<Key> parts;
            for(int i=int(rows.size())-1;i>=0;i--) if(set>>i&1){
                const auto &r=rows[i];
                int t=p;
                while(t<int(r.size())) {
                    int d=(r[t]+n-digit)%n;
                    if(!d) break;
                    u|=Bits(1)<<d;
                    if(t-p>=longest || weight(u)>capacity) return;
                    ++t;
                }
                if(!empty && t==p) return;
                ++t;
                if(t>=int(r.size())) continue;
                int group=0;
                for(int j=0;j<int(rows.size());j++) {
                    if(t<int(rows[j].size()) && equal(r.begin(),r.begin()+t,rows[j].begin()))
                        group|=1<<j;
                }
                assert((group&set)==group);
                if(i==__builtin_ctz(group)) parts.emplace_back(group,t);
            }
            add(id,u,parts);
        };
        if(empty) visit(v[p]);
        for(int j=p+1;j<int(v.size()) && j<=p+longest;j++) {
            int b=v[j];
            if(!seen[b]) visit(b);
            seen[b]=true;
        }
        if(int(v.size())-p<=longest)
            for(int b=n-1;b>=0;b--) if(!seen[b]) visit(b);
    }
    void build() {
        index({(1<<rows.size())-1,0});
        for(int i=0;i<int(nodes.size());i++) {
            if(route) ends(i); else first(i);
            stable_sort(nodes[i].edges.begin(),nodes[i].edges.end(),[](auto &a,auto &b) {
                return weight(a.mask)<weight(b.mask);
            });
        }
    }

    bool visit(Live active,Bits used,unsigned depth) {
        visited++;
        maxdepth=max(depth,maxdepth);
        if(visited%4096==0 && cpu()>deadline) throw Cap{};
        int fewest=1000, var=-1, difficulty=-1;
        for(int z=0;z<active.m;z++) {
            int j=route?active.m-1-z:z;
            const auto &node=nodes[active.v[j]];
            int count=0, smallest=100;
            for(const auto &e:node.edges) {
                int cost=weight(e.mask|used);
                if(cost>capacity) continue;
                ++count;
                smallest=min(cost,smallest);
                if(count>fewest) break;
            }
            if(!count) return false;
            if(count<fewest || (count==fewest && smallest>difficulty)) {
                fewest=count; difficulty=smallest; var=j;
            }
        }
        if(var<0) return true;
        const auto &node=nodes[active.v[var]];
        active.v[var]=active.v[--active.m];
        for(const auto &e:node.edges) {
            if(weight(e.mask|used)>capacity) continue;
            if(branches>=LIMIT) throw Cap{};
            ++branches;
            Live next=active;
            assert(e.m+next.m<=9);
            for(int i=0;i<e.m;i++) next.v[next.m++]=e.child[i];
            if(visit(next,used|e.mask,depth+1)) return true;
        }
        return false;
    }
    int solve(){
        if(cpu()>deadline) return -2;
        build();
        Live root{};
        root.m=1;
        try{return visit(root,0,0);}catch(Cap&){return -1;}
    }
};
int main(int argc,char **argv){
    assert(argc==3);
    int route=stoi(argv[1]);
    double deadline=stod(argv[2]);
    int n, longest, cap, k;
    while(cin>>n>>longest>>cap>>k) {
        Decision d{};
        d.route=route; d.deadline=deadline;
        assert(2<=n && n<=82 && 0<cap && cap<n && 0<k && k<=9);
        d.n=n;d.empty=longest<0;d.longest=abs(longest);d.capacity=cap;
        d.drop=route>=2;d.route=route%2;
        d.rows.resize(k);
        for(auto &r:d.rows) {
            int m;cin>>m;assert(m>=1&&m<=140);
            r.resize(m);
            for(auto &x:r){cin>>x;assert(x>=0&&x<n);}
        }
        int status=d.solve();
        cout<<status<<" "<<d.branches<<" "<<d.nodes.size()<<" "<<d.maxdepth<<" "<<cpu()<<"\n";
    }
}
