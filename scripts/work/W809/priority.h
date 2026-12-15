// Practice controls only. Use order heuristics that do not depend on names.
Wide observed, allowed[N][K+1];
bool tighten(){
    observed=0;
    for(int b=0;b<n;b++)if(!arcs[b].empty()){
        observed|=at(b);
        sort(arcs[b].begin(),arcs[b].end(),[](auto p,auto q){
            return countbits(p.first)<countbits(q.first);
        });
    }
    auto &line=stack[L];
    Wide all=at(n)-1;
    for(int m=2;m<=M;m++){
        Wide pool=0;
        for(int b=0;b<n;b++)if(line[b]&bit(m)){
            pool|=at(b);
            Wide prev=0,which=0;
            int last=0;
            for(auto [arc,i]:arcs[b]){
                if(visits[i].q[m]>last)which|=arc^prev;
                prev=arc;last=visits[i].q[m];
            }
            if(last<m-1)which|=all^at(b)^prev;
            allowed[b][m]=which;
        }
        for(Wide u=pool;u;u&=u-1){
            int b=first(u);
            for(Wide v=pool&allowed[b][m];v;v&=v-1)
                if(!(allowed[first(v)][m]&at(b)))allowed[b][m]^=at(first(v));
        }
        Wide old;
        do{
            old=pool;
            for(Wide u=pool;u;u&=u-1){
                int b=first(u);
                Wide can=allowed[b][m]&pool;
                bool ok=countbits(can)>=m-1;
                Wide prev=0;
                int last=0;
                for(auto [arc,i]:arcs[b]){
                    if(countbits((arc^prev)&can)<visits[i].q[m]-last){ok=false;break;}
                    prev=arc;last=visits[i].q[m];
                }
                if(!ok || countbits(can&~prev)<m-1-last){
                    line[b]^=bit(m);
                    pool^=at(b);
                }
            }
        }while(old!=pool);
    }
    Wide cost=0;
    for(int b=0;b<n;b++)cost+=price[high(line[b])];
    return cost<=unit*A;
}
int priority(Wide set){
    int best=first(set);
    for(Wide u=set;u;u&=u-1){
        int b=first(u);
        if(arcs[b].size()>arcs[best].size())best=b;
    }
    return best;
}
vector<int> digits(int d,int r,int start,int end){
    vector<pair<Wide,int>> costs;
    for(int a=start;a<end;a++){
        Wide total=0;
        for(int b=0;b<n;b++){
            Mask z=stack[d][(b+a)%n]&alone[r][b];
            for(int j=0;j<d && z!=1;j++){
                int h=order[j];
                z&=edges[r][h].table[(n+w[h]-a)%n][b];
            }
            total+=price[high(z)];
        }
        costs.emplace_back(total,a);
    }
    sort(costs.begin(),costs.end());
    vector<int> out;
    for(auto p:costs)out.push_back(p.second);
    return out;
}
