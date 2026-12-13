// Independent decision by domains of physical positions and common labels.
// No occurrence lists. Two passes propagate adjacent distances, then intersect
// possible labels for each token, delete fixed labels from other classes.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
#include <bitset>
using namespace std;
using Labels=bitset<83>;
using Places=bitset<160>;
struct State{
    vector<Places> pos;
    vector<Labels> allow;
};
struct Problem{
    int cut,n,t,g;
    vector<int> tok,weight;
    vector<int> row[2];
    long long nodes=0,limit=0;
    Places extend(Places a,bool rev){
        int width=1;
        a=rev?a>>1:a<<1;
        while(width<g+1){
            int d=min(width,g+1-width);
            a|=rev?a>>d:a<<d;
            width+=d;
        }
        return a;
    }
    bool solve(State s){
        if(limit && nodes>=limit)throw 1;
        ++nodes;
        while(true){
            auto old=s.allow;
            for(int i=1;i<n;i++)if(i!=cut)s.pos[i]&=extend(s.pos[i-1],false);
            for(int i=n-2;i>=0;i--)if(i+1!=cut)s.pos[i]&=extend(s.pos[i+1],true);
            for(int i=0;i<n;++i){
                auto& r=row[i>=cut];
                Labels seen;
                for(int j=0;j<r.size();j++)if(s.pos[i][j])seen.set(r[j]);
                s.allow[tok[i]] &= seen;
                if(s.allow[tok[i]].none())return false;
            }
            Labels used;
            for(auto& d:s.allow)if(d.count()==1){
                if((used&d).any())return false;
                used|=d;
            }
            for(auto& d:s.allow)if(d.count()>1){
                d&=~used;
                if(d.none())return false;
            }
            bool changed=false;
            for(int i=0;i<n;++i){
                auto& r=row[i>=cut];
                auto& d=s.allow[tok[i]];
                for(int j=0;j<r.size();j++)if(s.pos[i][j]&&!d[r[j]]){
                    s.pos[i].reset(j);
                    changed=true;
                }
            }
            if(!changed && old==s.allow)break;
        }
        int v=-1;
        for(int i=0;i<t;i++)if(s.allow[i].count()>1){
            if(v<0 || (weight[i]>1 && weight[v]==1) ||
               ((weight[i]>1)==(weight[v]>1) && s.allow[i].count()<s.allow[v].count()))v=i;
        }
        // Singleton labels and arc consistency on two paths suffice.
        if(v<0)return true;
        auto d=s.allow[v];
        for(int x=0;x<83;x++)if(d[x]){
            s.allow[v].reset();s.allow[v].set(x);
            if(solve(s))return true;
        }
        return false;
    }
    bool run(){
        cin>>cut>>n>>t>>g;
        tok.resize(n);weight.resize(t);
        for(auto& v:tok){cin>>v;weight[v]++;}
        for(auto& r:row){int z;cin>>z;assert(z<=160);r.resize(z);for(auto& x:r)cin>>x;}
        State s;
        s.allow.resize(t);s.pos.resize(n);
        for(auto& d:s.allow)d.set();
        for(int i=0;i<n;i++)for(int j=0;j<row[i>=cut].size();j++)s.pos[i].set(j);
        return solve(s);
    }
};
int main(){
    int count;cin>>count;
    while(count--){
        Problem p;
        bool ok=p.run();
        cout<<ok<<' '<<p.nodes<<endl;
    }
    return 0;
}
