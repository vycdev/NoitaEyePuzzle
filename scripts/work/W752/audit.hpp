#pragma once
#include "physical_check.hpp"
namespace audit752 {
using namespace physical;
// Independent implementation: from the physically swept possible
// counts, rebuild a directed matrix and run repeated all-pivot passes.
struct Audit : replay745::Check {
    using Check::Check;
    long long paths=0,viaMatrix=0;
    U reverse(U bits)const{
        U y=bits&1;
        for(bits&=~U(1);bits;bits&=bits-1)y|=U(1)<<(K+1-first(bits));
        return y;
    }
    U join(U a,U b)const{
        U out=0;
        while(b){
            int d=last(b);
            out|=((a>>(K+1-d))|(a<<d))&full;
            if(out==full)break;
            b^=U(1)<<d;
        }
        return out;
    }
    #include "pivots.hpp"
    bool pathsOK(bool& changed){
        if(sparse)return pivots(changed);
        bool active[166]={};
        for(int p=0;p<83*83;p++)if(counts[p]!=full)
            active[p/83]=active[83+p%83]=true;
        List ids;
        for(int i=0;i<166;i++)if(active[i])ids.push_back(i);
        int n=ids.size();
        vector<Cycle> a(n,Cycle(n,full));
        for(int i=0;i<n;i++){
            a[i][i]=1;
            for(int j=i+1;j<n;j++)if(ids[i]<83 && ids[j]>=83){
                a[i][j]=counts[83*ids[i]+ids[j]-83];
                a[j][i]=reverse(a[i][j]);
            }
        }
        bool more;
        do{
            more=false;
            for(int k=0;k<n;k++){
                List neighbors;
                for(int i=0;i<n;i++)if(i!=k && a[i][k]!=full)neighbors.push_back(i);
                for(int i:neighbors)for(int j:neighbors){
                    if(i==j)continue;
                    U u=a[i][k],v=a[k][j];
                    if(sizeOf(u)+sizeOf(v)>K+1)continue;
                    paths++;
                    U cur=a[i][j]&join(u,v);
                    if(!cur)return false;
                    if(cur!=a[i][j]){a[i][j]=cur;more=true;}
                }
            }
        }while(more);
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(ids[i]<83 && ids[j]>=83){
            auto& d=counts[83*ids[i]+ids[j]-83];
            if(d!=a[i][j]){d=a[i][j];changed=true;}
        }
        return true;
    }
    bool possible(){
        bool changed;
        do{
            if(!stable())return false;
            changed=false;
            if(!pathsOK(changed)){viaMatrix++;return false;}
        }while(changed);
        return true;
    }
    List index;
    // Match a time variable by its full request prefix, including
    // repeated coordinates. No solver decisions enter the lookup.
    template<class Problem>
    void bind(const Problem& q,const map<List,int>& lookup){
        index.assign(q.N,-1);
        index[0]=0;
        for(int v:q.edges){
            List prefix;
            for(int j=v;j;j=q.parent[j])prefix.push_back(q.x[j]);
            std::reverse(prefix.begin(),prefix.end());
            index[v]=lookup.at(prefix);
            assert(index[v]>0 && index[v]<int(grid.size()));
        }
        assert(q.edges.size()+1==grid.size());
    }
    template<class Problem>
    void bind(const Problem& q,const physical::Tree& tree){
        map<List,int> lookup;
        int n=0;
        for(int i=1;i<int(tree.a.size());i++)if(!tree.a[i].kids.empty()){
            List prefix;
            for(int j=i;j;j=tree.a[j].parent)prefix.push_back(tree.a[j].y);
            std::reverse(prefix.begin(),prefix.end());
            assert(lookup.emplace(prefix,++n).second);
        }
        bind(q,lookup);
    }
    #include "incremental.hpp"
    template<class Cuts> bool check(const Cuts& tree){
        // No domain passed from the solver. The two sides of each
        // partition cover the full parent, even for an unused pair.
        size_t pos=0;
        auto visit=[&](auto&& self)->bool{
            if(pos>=tree.size())return false;
            auto [key,w]=tree[pos++];
            if(key<0){
                if(seconds()>=end){cap=true;return false;}
                leaves++;
                auto prev=grid;
                auto old=counts;
                bool empty=!possible();
                grid.swap(prev);counts.swap(old);
                return empty;
            }
            if(key>=83*83){
                int v=index.at(key-83*83);
                auto prior=grid.at(v);
                cuts++;
                for(bool firstSide:{true,false}){
                    bool any=false;
                    auto& g=grid[v];
                    for(auto& row:g.a)for(int j=0;j<int(row.time.size());j++){
                        int n=max(0,min(82,int(w)+1-82*(g.base+j)));
                        U low=(U(1)<<n)-1;
                        row.time[j]&=firstSide?low:~low;
                        any|=bool(row.time[j]);
                    }
                    if(!any || !self(self))return false;
                    grid[v]=prior;
                }
                return true;
            }
            if(w&~full)return false;
            U u=counts[key];
            if(!(u&w) || !(u&~w))return false;
            cuts++;
            counts[key]=u&w;
            if(!self(self))return false;
            counts[key]=u&~w;
            if(!self(self))return false;
            counts[key]=u;
            return true;
        };
        return visit(visit) && pos==tree.size() && leaves==cuts+1;
    }
};
}
