#define PRICES
#include "blocks.cpp"
namespace {
struct Paid:Solver {
    Mask paid=0;
    vector<int> freq;
    int discharged=0;
    Paid(Rules &q,int cheap):Solver(q){
        freq=q.order;
        sort(freq.begin(),freq.end(),[&](int a,int b){
            return make_pair(r.occ[a].size(),a)<make_pair(r.occ[b].size(),b);
        });
        for(int i=0;i<cheap;i++)paid|=bit(freq[i]);
    }
    void cover(Mask yes,Mask free){
        if(nodes>=5000000)throw runtime_error("nodes");
        ++nodes;
        if(countbits((yes|free)&~paid)<=1){
            log.push_back({-3,0,0});return;
        }
        if(countbits(yes)+countbits(free)==m)yes|=free;
        if(countbits(yes)==m){
            int ok=physical(yes);
            if(ok){
                Mask u=yes&~paid;
                for(int y:freq)if((bit(y)&u)&&countbits(u)>1){
                    paid|=bit(y);u^=bit(y);
                }
            }
            log.push_back({-2,ok,0});return;
        }
        Mask split=free;
        int best=N+1;
        for(Mask u=yes;u;u&=u-1)if(!constraint(low(u),yes,free,split,best))return;
        if(countbits(yes&~paid)<2){
            if(split&~paid)split &= ~paid;
            else split=free&~paid;
        }
        int y=low(split);
        for(Mask t=split;t;t&=t-1)if(r.occ[low(t)].size()>r.occ[y].size())y=low(t);
        log.push_back({y,0,0});
        cover(yes|bit(y),free^bit(y));
        cover(yes,free^bit(y));
    }
    Mask verify(size_t &at,Mask yes,Mask free){
        auto q=log.at(at++);
        int left=m-countbits(yes),available=countbits(free);
        if(q.code>=0){
            Mask y=bit(q.code);
            assert((free&y)&&available>left&&left>0);
            Mask v=verify(at,yes|y,free-y);
            return v+verify(at,yes,free-y);
        }
        if(q.code==-1)check(q.i,q.j,yes,free);
        if(q.code==-2){
            assert(left==0||left==available);
            if(left)yes|=free;
            bool ok=replay(yes);
            assert(ok==q.i);
            if(ok)assert(countbits(yes&paid)>=m-1);
        }
        if(q.code==-3){
            assert(countbits((yes|free)&paid)+1>=countbits(yes|free));discharged++;
        }
        return r.volume[available][left];
    }
    void price(int size,int mode){
        prepare(size,mode);
        log.clear();
        Mask live=bit(r.n)-1;
        bool changed=true;
        while(changed && countbits(live)>=m && countbits(live&~paid)>1){
            changed=false;
            for(int y:r.order)if(live&bit(y)){
                if(nodes>=5000000)throw runtime_error("nodes");
                ++nodes;
                Mask branch=0;int best=N+1;
                if(!constraint(y,bit(y),live^bit(y),branch,best)){
                    live^=bit(y);changed=true;
                    if(countbits(live)<m)break;
                }
            }
        }
        size_t limit=log.size();
        if(countbits(live)>=m)cover(0,live);
        Mask available=bit(r.n)-1,covered=0;
        size_t idx=0;
        for(;idx<limit;idx++){
            Proof q=log[idx];assert(q.code==-1);
            int y=r.events[q.i].y;
            assert(available&bit(y));available^=bit(y);
            check(q.i,q.j,bit(y),available);
            covered+=r.volume[countbits(available)][m-1];
        }
        if(countbits(available)>=m)covered+=verify(idx,0,available);
        assert(idx==log.size()&&covered==r.volume[r.n][m]);
    }
};
}
int main(){
    Packet p;
    int lines,hi,cheap;
    while(cin>>p.n>>p.origin>>p.mode>>lines>>hi>>cheap){
        clock_t c=clock();
        p.rows.resize(lines);
        for(auto&row:p.rows){
            int n;cin>>n;row.resize(n);
            for(int &y:row)cin>>y;
        }
        Rules r(p);
        Paid s(r,cheap);
        s.state(p.origin,1,1);
        try{
            for(int m=2;m<=hi;m++)s.price(m,p.mode);
            cout<<countbits(s.paid)<<" "<<s.nodes<<" "<<s.discharged<<" "<<clock()-c<<" "<<digits(s.paid)<<endl;
        }catch(runtime_error&){cout<<p.n<<" "<<s.nodes<<" -1 "<<clock()-c<<" 0"<<endl;}
    }
}
