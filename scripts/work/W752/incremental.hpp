// Included in Audit. Same one-tick physical projections and all-pivots
// modular check, but reuse the independent parent's fixpoint. Copying
// sibling masks from that parent keeps failed branches disjoint.
vector<List> incidence,affected;
void setup(){
    incidence.resize(grid.size());affected.resize(counts.size());
    for(int i=0;i<int(edges.size());i++){
        auto &e=edges[i];
        incidence[e.source].push_back(i);
        incidence[e.goal].push_back(i);
        for(auto& a:grid[e.source].a)for(auto& b:grid[e.goal].a)
            affected[83*a.reader+b.reader].push_back(i);
    }
}
bool settle(int origin,int pair){
    List work;
    vector<bool> seen(edges.size());
    auto push=[&](int i){
        if(!seen[i]){seen[i]=true;work.push_back(i);}
    };
    if(pair>=0){for(int i:affected[pair])push(i);}
    else if(origin>=0){for(int i:incidence[origin])push(i);}
    else for(int i=0;i<int(edges.size());i++)push(i);
    vector<U> before=counts;
    for(;;){
        while(!work.empty()){
            int i=work.back();work.pop_back();seen[i]=false;
            auto& e=edges[i];
            bool change=false;
            if(!sweep(e,change))return false;
            if(change)for(int v:{e.source,e.goal})for(int j:incidence[v])if(j!=i)push(j);
        }
        // Dirty cells also wake occurrences on disconnected panel paths.
        bool changed=false;
        if(!pathsOK(changed)){viaMatrix++;return false;}
        for(int p=0;p<int(counts.size());p++)if(before[p]!=counts[p]){
            before[p]=counts[p];
            for(int j:affected[p])push(j);
        }
        if(work.empty())return true;
    }
}
template<class Cuts> bool incremental(const Cuts& tree){
    setup();
    size_t pos=0;
    auto visit=[&](auto&& self,int origin,int pair)->bool{
        if(pos>=tree.size())return false;
        if(seconds()>=end){cap=true;return false;}
        auto [key,w]=tree[pos++];
        bool ok=settle(origin,pair);
        if(key<0){leaves++;return !ok;}
        if(!ok)return false;
        cuts++;
        int at=-1;
        if(key>=83*83)at=index.at(key-83*83);
        else if((w&~full) || !(counts[key]&w) || !(counts[key]&~w))return false;
        auto oldMat=mat;
        auto initial=grid;
        auto prior=counts;
        for(bool low:{true,false}){
            if(at>=0){
                bool any=false;
                auto& g=grid.at(at);
                for(auto& r:g.a)for(int t=0;t<int(r.time.size());t++){
                    int begin=82*(g.base+t);
                    U mask=(U(1)<<max(0,min(82,int(w)-begin+1)))-1;
                    r.time[t]&=low?mask:~mask;
                    any|=bool(r.time[t]);
                }
                if(!any)return false;
            }else counts[key]&=low?w:~w;
            if(!self(self,at,at>=0?-1:key))return false;
            if(low){grid=initial;counts=prior;mat=oldMat;}
        }
        return true;
    };
    return visit(visit,-1,-1) && leaves==cuts+1 && pos==tree.size();
}
