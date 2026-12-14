// Full delayed products and independent all-pair distance replay.
#define main unused_delay_main
#include "delay.cpp"
#undef main
#include <tuple>

struct Shift {
    int n,m,p;
    Packet rows;
    Group g;
    Graph adj,order{};
    Product prod,pairProduct;
    int fact[10]{1};
    vector<int> first,second,mergers,excess;
    vector<array<Group,5>> support;
    long frontier=0,pairs=0,comparisons=0;
    int compat[9][9]{};
    // At time d exactly d+1 panels have started. The next launch
    // occurs at time d+1 whether or not a proposal has been accepted.
    void advance(int d,const Pos& old,vector<Pos>& out) const {
        Group legal=g;
        bool active=false;
        for(int s=0;s<=d;s++) {
            int i=order[s];
            if(old[i]>=prod.events[i].size()) continue;
            active=true;
            auto [x,b]=prod.events[i][old[i]];
            legal &= bit(x)|(b>=0?bit(b):0);
            if(!legal) return;
        }
        if(!active) {out.push_back(old);return;}
        for(Group z=legal;z;z&=z-1) {
            int x=least(z);
            Pos v=old;
            for(int s=0;s<=d;s++) {
                int i=order[s];
                if(v[i]<prod.events[i].size() && prod.events[i][v[i]].card==x) ++v[i];
            }
            out.push_back(v);
        }
    }
    void grow(int d,int available,int code,const vector<Pos>& live) {
        ++frontier;
        int next=d?available&adj[order[d-1]]:available;
        for(;next;next&=next-1) {
            int i=__builtin_ctz(next);
            order[d]=i;
            int id=code+fact[m-d-1]*__builtin_popcount(available&((1<<i)-1));
            if(d+1==m) {
                for(auto& state:live) if(prod.dfs(state)) {first.push_back(id);break;}
            } else {
                vector<Pos> following;
                for(auto& state:live) advance(d,state,following);
                if(following.empty()) continue;
                if(following.size()>1) {
                    sort(following.begin(),following.end());
                    following.erase(unique(following.begin(),following.end()),following.end());
                }
                grow(d+1,available^(1<<i),id,following);
            }
        }
    }
    // For a pair separated by t proposals, the earlier panel can
    // consume up to t events. Any enabled rejection before or at
    // the cursor can absorb an arbitrary number of surplus proposals.
    void distances() {
        pairProduct.m=2;
        for(int i=0;i<m;i++) {
            fill(compat[i],compat[i]+9,0);
            const auto& a=prod.events[i];
            pairProduct.events[0]=a;
            for(int j=0;j<m;j++) if(i!=j) {
                pairProduct.events[1]=prod.events[j];
                pairProduct.dead.clear();
                bool slack=false;
                int start=m;
                for(int pos=0;pos<m && pos<=int(a.size());pos++) {
                    if(pos==int(a.size()) || a[pos].bar>=0) slack=true;
                    Pos state{};state[0]=pos;
                    if(!pairProduct.dfs(state)) continue;
                    compat[i][pos]|=1<<j;
                    if(slack) {start=pos;break;}
                }
                for(int t=start;t<m;t++) compat[i][t]|=1<<j;
            }
            assert(m==1 || adj[i]==compat[i][1]);
        }
    }
    // Independent full intersection along a fixed order. Expand a
    // proposal from the first active request and check every other
    // possible rejection by scanning all active panels.
    bool play(int t,Pos cursor) const {
        int f=-1;
        for(int j=0;j<m && j<=t;j++) {
            int i=order[j];
            if(cursor[i]!=prod.events[i].size()) {f=i;break;}
        }
        if(f==-1) return t>=m-1 || play(t+1,cursor);
        auto [card,bar]=prod.events[f][cursor[f]];
        for(int x:{card,bar}) if(x>=0) {
            Pos next=cursor;
            bool ok=true;
            for(int j=0;j<m && j<=t;j++) {
                int i=order[j];
                if(cursor[i]==prod.events[i].size()) continue;
                auto [y,b]=prod.events[i][cursor[i]];
                if(x==y) ++next[i];
                else if(x!=b) {ok=false;break;}
            }
            if(ok && (t<m-1 || next!=cursor) && play(t+1,next)) return true;
        }
        return false;
    }
    void complete(int d,int available) {
        ++pairs;
        if(!available) {
            ++comparisons;
            if(play(0,{})) {
                int rank=0;
                for(int i=0;i<m;i++) for(int j=i+1;j<m;j++)
                    rank+=fact[m-i-1]*(order[j]<order[i]);
                second.push_back(rank);
            }
            return;
        }
        int next=available;
        for(int i=0;i<d;i++) next&=compat[order[i]][d-i];
        for(;next;next&=next-1) {
            int i=__builtin_ctz(next);
            order[d]=i;
            complete(d+1,available^(1<<i));
        }
    }
    void run(int total,int detail) {
        rows.resize(m);
        for(auto& r:rows) {
            int k;cin>>k;
            r.resize(k);
            for(int& x:r) cin>>x;
        }
        for(int i=1;i<=m;i++) fact[i]=fact[i-1]*i;
        support.resize(fact[m]);mergers.resize(fact[m]);excess.resize(fact[m]);
        for(int trial=0;trial<total;trial++) {
            uint64_t low,high;
            cin>>low>>high;
            g=low|(Group(high)<<64);
            for(int i=0;i<m;i++) cin>>adj[i];
            prod.project(rows,p,g);
            prod.dead.clear();
            first.clear();second.clear();
            grow(0,(1<<m)-1,0,vector<Pos>(1));
            distances();
            complete(0,(1<<m)-1);
            assert(first==second);
            for(int id:first) {
                mergers[id]+=pop(g)-1;
                excess[id]+=pop(g)-2;
                if(pop(g)<=4) support[id][pop(g)]|=g;
                else support[id][0]|=g;
            }
            if(!first.empty()) {
                cout<<decimal(g)<<" "<<first.size()<<" "<<(first.front()==0)
                    <<" "<<(first.back()==fact[m]-1);
                if(detail) for(int id:first) cout<<" "<<id;
                else cout<<" "<<first.front();
                cout<<"\n";
            }
        }
        int best=0,best2=0,either=0,large=0;
        for(int i=0;i<fact[m];i++) {
            auto& a=support[i];
            if(a[0]) {large++;continue;}
            Group four=a[4],three=a[3]&~four,two=a[2]&~(four|three);
            int b=pop(four|three|two)+excess[i];
            int price=9*pop(four)+8*pop(three)+6*pop(two);
            best=max(best,b);
            best2=max(best2,price);
            either=max(either,min(price/12,b/2));
        }
        cout<<"end "<<frontier<<" "<<pairs<<" "<<comparisons<<" "
            <<*max_element(mergers.begin(),mergers.end())<<" "
            <<*max_element(excess.begin(),excess.end())<<" "
            <<count_if(excess.begin(),excess.end(),[](int x){return x>=9;})<<" "
            <<best<<" "<<best2<<" "<<either<<" "<<large<<"\n";
        cout.flush();
    }
};
#ifndef OVERLAP_LIB
int main(){
    ios::sync_with_stdio(false);
    int total,detail;
    while(true) {
        Shift a;
        if(!(cin>>a.n>>a.m>>a.p>>total>>detail)) return 0;
        a.run(total,detail);
    }
    return 0;
}
#endif
