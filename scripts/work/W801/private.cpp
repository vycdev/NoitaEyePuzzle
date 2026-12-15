#define W801_PRIVATE
#include "phase.cpp"
#include <map>
#include <set>
using Triple=array<int,3>;
using Hits=map<Triple,int>;
struct Query {
    Matrix z;
    int stop,dir,delay,gap,queries;
    array<vector<pair<int,int>>,N> occurrences;
    vector<vector<Deck>> last;
    Query(){
        int m;
        cin>>stop>>dir>>delay>>gap>>queries>>m;assert(cin && m>=1 && m<=9);
        z.resize(m);last.resize(m);
        for(int p=0;p<m;p++){
            int length;cin>>length;assert(cin && length>=0 && length<=H);
            z[p].resize(length);
            Deck recent;
            recent.fill(-1);
            for(int t=0;t<length;t++){
                int x;cin>>x;assert(cin && x>=0 && x<N);
                z[p][t]=x;last[p].push_back(recent);
                recent[x]=t;
                occurrences[x].push_back({p,t});
            }
        }
        assert(cin);
    }
    // Return 0 if illegal, otherwise bit 0/1 for ordinary/always skip
    // and bit 2 for discretionary skip.
    int direct(Triple g,const Wide* after,int step)const{
        bool plain=true,skip=true;
        for(auto& row:z){
            int prev=-1;
            for(int t=0;t<int(row.size());t++){
                int y=row[t];
                if(y!=g[0] && y!=g[1] && y!=g[2])continue;
                if(prev==y)skip=false;
                for(int x:g)if(x!=y && !(after[t*step][y]>>x&1)){
                    if(prev!=x)return 0;
                    plain=false;
                }
                prev=y;
            }
        }
        return 4+plain+2*skip;
    }
    int check(Triple g,const Wide* before,int step)const{
        int flags=7;
        U group=(one<<g[0])|(one<<g[1])|(one<<g[2]);
        for(int y:g)for(auto [p,t]:occurrences[y]){
            U high=before[t*step][y]&group;
            auto& prev=last[p][t];
            int mx=max({prev[g[0]],prev[g[1]],prev[g[2]]});
            if(mx>=0 && prev[y]==mx)flags&=~2;
            if(high){
                if((high&(high-1)) || mx<0 || prev[low(high)]!=mx)return 0;
                flags&=~1;
            }
        }
        return flags;
    }
};
struct Tally {
    long long edges=0,trials=0,triangles=0,optional=0,permanent=0,fours=0;
    set<Triple> all,safe;
};
void insert(Tally& result,const Hits& found){
    for(auto& [g,b]:found){
        result.all.insert(g);
        result.optional++;
        if(b&3){result.safe.insert(g);result.permanent++;}
    }
    if(found.size()<4)return;
    for(auto& [g,b]:found)for(int w=g[2]+1;w<N;w++){
        Triple a={g[0],g[1],w},c={g[0],g[2],w},d={g[1],g[2],w};
        if(found.count(a)&&found.count(c)&&found.count(d)){
            result.fours++;
            for(auto q:{g,a,c,d})result.safe.insert(q);
        }
    }
}
int main(){
    int mode,depth,m;
    double cap;
    cin>>mode>>depth>>m>>cap;
    vector<Query> queries(m);
    double start=now(),cpu[2]={};
    Clock normal(83+depth+(H-1)*164,false);
    cpu[0]=now()-start;start=now();
    Clock other(83+depth+(H-1)*164,true);
    cpu[1]=now()-start;
    vector<Trace> route[2];
    for(int s:{0,1}){
        start=now();
        for(auto& q:queries)route[s].emplace_back(q.z,q.stop,s);
        cpu[s]+=now()-start;
    }
    vector<Tally> results(m);
#ifdef W801_COMPARE
    assert(!mode && m==1);
    map<vector<int>,array<int,3>> witness;
#endif
    vector<uint16_t> flat,edges;
    vector<Hits> records;
    for(int phase=0;phase<(mode?1:84);phase++){
        flat.clear();records.clear();
        for(int r:{0,1}){
            start=now();
            size_t index=0,which=0;
            for(int delta=0;delta<=(mode?0:depth);delta++){
                for(int j=0;j<m;j++){
                    auto& q=queries[j];
                    if(!mode && delta==depth && q.stop==9)continue;
                    int step=81+(mode?q.gap:phase);
                    for(int d=0;d<(mode?1:2);d++){
                        auto& schedule=(r?other:normal).m[mode?q.dir:d];
                        auto ptr=schedule.data()+q.stop+(mode?q.delay:delta);
                        auto& item=results[j];
                        edges.clear();
                        if(!r){
                            route[0][j].graph<false>(ptr,step,edges);
                            if(mode)edges.erase(lower_bound(edges.begin(),edges.end(),q.queries*N),edges.end());
                            flat.push_back(edges.size());
                            flat.insert(flat.end(),edges.begin(),edges.end());
                        }else{
                            route[1][j].graph<true>(ptr,step,edges);
                            if(mode)edges.erase(lower_bound(edges.begin(),edges.end(),q.queries*N),edges.end());
                            assert(index<flat.size() && flat[index++]==edges.size());
                            for(auto edge:edges)assert(flat[index++]==edge);
                            item.trials++;item.edges+=edges.size();
#ifdef W801_COMPARE
                            for(int e:edges)witness.emplace(vector<int>{e%N,e/N},array<int,3>{delta,phase,d});
#endif
                        }
                        if(edges.size()<3)continue;
                        if(!r){
                            Hits hits;
                            // Each triangle closes two edges sharing their
                            // largest endpoint. Test for the remaining edge.
                            for(size_t i=0;i<edges.size();i++){
                                int z=edges[i]/N,x=edges[i]%N;
                                for(size_t k=i+1;k<edges.size() && edges[k]/N==z;k++){
                                    int y=edges[k]%N;
                                    if(binary_search(edges.begin(),edges.begin()+i,y*N+x)){
                                        Triple g={x,y,z};
                                        hits[g]=q.direct(g,ptr,step);
                                    }
                                }
                            }
                            if(!hits.empty())records.push_back(std::move(hits));
                        }else{
                            Wide forward{};
                            for(int e:edges)forward[e%N]|=one<<(e/N);
                            Hits check;
                            for(int e:edges){
                                int x=e%N,y=e/N;
                                for(U v=forward[x]&forward[y];v;v&=v-1){
                                    Triple g={x,y,low(v)};
                                    check[g]=q.check(g,ptr,step);
                                }
                            }
                            if(!check.empty()){
                                assert(which<records.size() && records[which++]==check);
                                item.triangles+=check.size();
                                for(auto it=check.begin();it!=check.end();){
                                    if(!it->second)it=check.erase(it);
                                    else ++it;
                                }
                                insert(item,check);
#ifdef W801_COMPARE
                                for(auto& hit:check)witness.emplace(vector<int>(hit.first.begin(),hit.first.end()),
                                        array<int,3>{delta,phase,d});
#endif
                            }
                        }
                    }
                }
                if(delta%32==0 && cpu[r]+now()-start>cap-1){
                    cout<<"CAP "<<r<<" "<<phase<<endl;
                    return 0;
                }
            }
            if(r)assert(index==flat.size() && which==records.size());
            cpu[r]+=now()-start;
        }
        cout<<"T "<<phase<<" "<<cpu[0]<<" "<<cpu[1]<<endl;
    }
    for(int j=0;j<m;j++){
        auto& a=results[j];
        cout<<"R "<<j<<" "<<a.trials<<" "<<a.edges<<" "<<a.triangles<<" "<<a.optional<<" "<<a.permanent
            <<" "<<a.fours<<" "<<a.all.size()<<" "<<a.safe.size();
        for(const auto* groups:{&a.all,&a.safe})
            for(auto g:*groups)cout<<" "<<(g[0]*N+g[1])*N+g[2];
        cout<<"\n";
    }
#ifdef W801_COMPARE
    for(auto& [group,schedule]:witness){
        cout<<"W";
        for(int x:schedule)cout<<" "<<x;
        for(int x:group)cout<<" "<<x;
        cout<<"\n";
    }
#endif
    cout<<"END "<<cpu[0]<<" "<<cpu[1]<<endl;
}
