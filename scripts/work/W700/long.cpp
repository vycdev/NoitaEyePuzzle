#include "fast.hpp"
#include <unordered_set>
using Mask83=__uint128_t;

// Main search stores all future slot positions by symbol, once per label.
// Independent search stores all 83 cards and uses gather maps per prefix.
struct Long {
    int n,A;
    bool first,check;
    Wire w;
    vector<pair<int,int>> pairs;
    int escape[83]{},used=0,cap;
    vector<Wire> future;
    vector<unordered_set<string>> cache;
    vector<Perm> products;
    Long(int size,const Wire& line,int width,bool before,const vector<pair<int,int>>& seq,
         bool verify,int budget):n(size),A(width),first(before),check(verify),w(line),
                              pairs(seq),cap(budget),future(w.size()),cache(w.size()){
        Perm p=identity();
        products.push_back(p);
        for(auto [i,j]:pairs){
            if(!first || (i && j)) swap(p[i],p[j]);
            products.push_back(p);
        }
        // Grow predecessor sets to a fixed point. Arrival at zero is
        // credited even if it would not actually help the future card.
        for(int i=A+1;i<n;i++) escape[i]=1000;
        for(int gap=1;gap<=n;gap++){
            bool changed=false;
            for(int i=0;i<n;i++) if(escape[i]<gap){
                for(auto& d:products) if(escape[d[i]]>gap){
                    escape[d[i]]=gap;
                    changed=true;
                }
            }
            if(!changed) break;
        }
        for(int k=0;k<int(w.size());k++){
            bool seen[83]{};
            for(int i=k;i<int(w.size());i++) if(!seen[w[i]]){
                future[k].push_back(i);
                seen[w[i]]=true;
            }
        }
    }
    int visit(const Perm& d,int k){
        Perm pos=inverse(d);
        int r=pos[w[k]];
        if(!r || r>A) return 0;
        if(k+1==int(w.size())) return 1;
        string key;
        if(check){
            key.assign(reinterpret_cast<const char*>(d.v),n);
            // Independent on-demand trajectory of each pending label,
            // granting an escape at zero. Avoid the distance table here.
            for(int i:future[k]){
                int x=pos[w[i]];
                if(x<=A) continue;
                Mask83 here=Mask83(1)<<x;
                bool ok=false;
                for(int gap=0;gap<i-k && !ok;gap++){
                    Mask83 old=here;
                    for(int t=0;t<n && !ok;t++) if((old>>t)&1){
                        int slot=t;
                        for(auto [a,b]:pairs){
                            if(first && (!a || !b)) continue;
                            slot=slot==a?b:slot==b?a:slot;
                            if(slot<=A){ok=true;break;}
                            here|=Mask83(1)<<slot;
                        }
                    }
                    if(old==here) break;
                }
                if(!ok) return 0;
            }
        }else{
            for(int i:future[k]) if(escape[pos[w[i]]]>i-k) return 0;
            key.reserve(future[k].size());
            for(int i:future[k]) key.push_back(pos[w[i]]);
        }
        if(cache[k].count(key)) return 0;
        if(used>=cap) return -1;
        used++;
        Perm full=d;
        if(first) swap(full[0],full[r]);
        if(!check) for(auto [a,b]:pairs) if(!first || (a && b)) swap(full[a],full[b]);
        for(int j=pairs.size();j>=0;j--){
            Perm after=full;
            if(check) for(int x=0;x<n;x++) after[x]=full[products[j][x]];
            if(!first) swap(after[0],*find(after.v,after.v+n,w[k]));
            int result=visit(after,k+1);
            if(result!=0) return result;
            if(!check && j){
                auto [a,b]=pairs[j-1];
                if(!first || (a && b)) swap(full[a],full[b]);
            }
        }
        cache[k].insert(std::move(key));
        return 0;
    }
};
int main(){
    Record rec;
    auto start=chrono::steady_clock::now();
    int ncase;
    cin>>ncase;
    for(int id=0;id<ncase;id++){
        int n,first,A,L,q;
        cin>>n>>first>>A>>L>>q;
        vector<pair<int,int>> pairs(L);
        for(auto& ab:pairs) cin>>ab.first>>ab.second;
        Perm d=identity();
        for(int j=0;j<n;j++){int c;cin>>c;d[j]=c;}
        Wire line(q);
        for(int& v:line) cin>>v;
        int a=Long(n,line,A,first,pairs,false,5000).visit(d,0);
        int b=Long(n,line,A,first,pairs,true,10000).visit(d,0);
        cout<<"control "<<id<<' '<<a<<' '<<b<<"\n";
    }
    int cases;
    cin>>cases;
    struct Cell {int t,m,h,A,dir,first,result;};
    vector<Cell> menu(cases);
    for(auto& row:menu){
        auto& [t,m,h,A,dir,first,r]=row;
        cin>>t>>m>>h>>A>>dir>>first>>r;
        assert(cin);
    }
    int checks=0,id=0;
    for(int length:{16,0}) for(auto& row:menu){
        if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=360) goto done;
        auto [t,m,h,A,dir,first,r]=row;
        if(!length && !r) continue;
        vector<pair<int,int>> pairs;
        for(int j=0;j<82;j++){
            int u=(t+j*dir+82)%82;
            pairs.emplace_back(82-u,rec.j[u]);
        }
        auto& w=rec.lines[m];
        Perm d=rec.deck;
        if(h) swap(d[0],*find(d.v,d.v+83,w[2]));
        Wire line(w.begin()+3,length?w.begin()+3+length:w.end());
        Long longtest(83,line,A,first,pairs,false,length?100000:5000);
        int result=longtest.visit(d,0);
        if(length){
            assert(result==r);
            checks++;
        }else{
            int replay=-2;
            if(result==0){
                replay=Long(83,line,A,first,pairs,true,10000).visit(d,0);
                assert(replay!=1);
            }
            cout<<"case "<<id<<' '<<result<<' '<<longtest.used<<' '<<replay<<"\n";
            id++;
            if(id%500==0) cerr<<id<<" full panels"<<endl;
        }
    }
done:
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<' '<<checks<<endl;
}
