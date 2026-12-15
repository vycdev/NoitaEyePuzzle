// At a full word, enforce exact interval chains using only partners whose
// size masks still contain m. Reverse route counts the complementary gaps.
bool terminal(){
    Line domain;domain.fill(full);
    vector<pair<int,int>> ends[N];
    Wide window[N][N];
    for(int b=0;b<n;b++){
        window[b][0]=0;
        for(int k=1;k<n;k++)window[b][k]=window[b][k-1]|at((b+(rev?k:n-k))%n);
    }
    for(int i=0;i<int(visits.size());i++){
        auto &v=visits[i];
        ends[(v.base+w[v.r])%n].emplace_back(rev?n-1-v.y:v.y,i);
    }
    for(int b=0;b<n;b++)sort(ends[b].begin(),ends[b].end());
    for(int m=2;m<=M;m++){
        Wide possible=at(n)-1;
        while(possible){
            Wide next=0;
            if(countbits(possible)<m){possible=0;break;}
            for(Wide u=possible;u;u&=u-1){
                int b=first(u),prev=0,lo=0,hi=0;
                for(auto [width,i]:ends[b]){
                    int avail=countbits(possible&window[b][width]);
                    auto &v=visits[i];
                    lo=max(lo,int(v.q[m]));
#ifdef BANDS
                    hi=min(hi+avail-prev,int(v.upper[m]));
#else
                    hi=min(hi+avail-prev,int(v.q[m]));
#endif
                    if(lo>hi)break;
                    prev=avail;
                }
                if(lo<=hi && hi+countbits(possible)-1-prev>=m-1)next|=at(b);
            }
            if(next==possible)break;
            possible=next;
        }
        for(int b=0;b<n;b++)if(!(possible&at(b)))domain[b]^=bit(m);
    }
    Wide cost=0;
    for(int b=0;b<n;b++)cost+=price[high(domain[b])];
    return cost<=unit*maxA;
}
