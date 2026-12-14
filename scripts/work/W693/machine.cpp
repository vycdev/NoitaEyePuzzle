// Finite support obstruction on signed and unsigned 32-bit exponents.
#define W693_EVENT_LIBRARY
#include "local.cpp"
#include <tuple>
using Int=int64_t;
using Entry=pair<int,Mask>;
constexpr Mask INVALID=1; // bit zero never belongs to a legal rank set
constexpr Int LOWER=-(Int(1)<<31),UPPER=(Int(1)<<32)-1;
constexpr int CAP=200000;
int weight(Mask value){
    return __builtin_popcountll(uint64_t(value))+__builtin_popcountll(uint64_t(value>>64));
}
int mod(Int x,int n){int r=int(x%n);return r<0?r+n:r;}
struct Panel{
    Row d,p;
    int period,local,last;
    vector<Event> events;
    vector<Mask> sets;
    int allowed=0;
    void read(){
        int n;
        cin>>period>>local>>n;
        d=readrow();p=readrow();
        events.resize(n);
        for(auto& step:events)step.read();
        cin>>last;
    }
    Mask trace(Int k,int len,Mask used,int limit,int move)const{
        Row deck=d,position=p;
        for(int i=0;i<len;++i){
            const auto& event=events[i];
            int a=power(mod(k,event.n),event.v,event.n);
            int b=1;
            for(int j=0;j<event.v;++j)b=mod(Int(b)*k,event.n);
            b%=event.n;
            assert(a==b);
            Row old=deck;
            auto& get=event.q[a];
            auto& send=event.s[b];
            for(int j=0;j<83;++j){
                deck[j]=old[get[j]];
                position[j]=send[position[j]];
            }
            int g=(i+1==int(events.size()))?last:events[i+1].g;
            int r=int(find(deck.begin(),deck.end(),g)-deck.begin());
            assert(r>0 && r<83 && r==position[g]);
            used|=Mask(1)<<r;
            if(weight(used)>limit)return INVALID;
            if(i+1==len)break;
            if(move==0)swap(deck[0],deck[r]);
            else if(move==1)rotate(deck.begin(),deck.begin()+r,deck.begin()+r+1);
            else rotate(deck.begin(),deck.begin()+r,deck.end());
            for(int j=0;j<83;++j){
                int y=position[j];
                if(move==0)position[j]=y==0?r:(y==r?0:y);
                if(move==1)position[j]=y==r?0:y+(y<r);
                if(move==2)position[j]=(83+y-r)%83;
            }
        }
        return used;
    }
    void prepare(int move,int lim,Mask base){
        for(int r=0;r<period;++r){
            Mask z=trace(r,local,base,lim,move);
            sets.push_back(z);
            allowed+=z!=INVALID;
        }
    }
};
struct Tally{
    Int count=0,sieved=0;
    uint64_t audit=0;
    int verdict=1; // 1 proof, 0 compatible, -1 cap
};
Tally sieve(const vector<Panel>& panels,Int low,Int high,int limit,int move,
            Mask base,bool reverse,bool toy=false) {
    auto& first=panels[0];
    int step=first.period;
    Tally tally;
    for(int r=0;r<step;++r){
        int a=reverse?step-1-r:r;
        Mask start=first.sets[a];
        if(start==INVALID)continue;
        Int begin=reverse?high-mod(high-a,step):low+mod(a-low,step);
        for(Int k=begin;k<=high && k>=low;k+=reverse?-step:step){
            ++tally.count;
            Mask used=start;
            for(int j=1;j<int(panels.size());++j){
                auto& panel=panels[j];
                int n=panel.period;
                int residue=reverse?mod(high%n-(high-k)%n,n):mod(k,n);
                used|=panel.sets[residue];
                if((used&INVALID) || weight(used)>limit)break;
            }
            if((used&INVALID) || weight(used)>limit)continue;
            if(tally.sieved==CAP){tally.verdict=-1;return tally;}
            ++tally.sieved;
            tally.audit+=uint64_t(k)*uint64_t(k)+3*uint64_t(k);
            if(toy)continue;
            Mask seen=base;
            for(auto& panel:panels){
                seen=panel.trace(k,int(panel.events.size()),seen,limit,move);
                if(seen==INVALID)break;
            }
            if(seen!=INVALID){tally.verdict=0;return tally;}
        }
    }
    return tally;
}
void toys(){
    for(int m=2;m<=10;++m)for(int n=2;n<=12;++n)for(int budget=1;budget<=4;++budget){
        vector<Panel> p(2);
        p[0].period=m;p[1].period=n;
        for(int j=0;j<2;++j)for(int r=0;r<p[j].period;++r)
            p[j].sets.push_back((r+2*j)%5==0?INVALID:((r*j+r+1)%16)<<1);
        Int count=0;
        for(Int e=-123;e<=107;++e){
            Mask mask=p[0].sets[int(e+200*m)%m]|p[1].sets[int(e+200*n)%n];
            count+=!(mask&1) && weight(mask)<=budget;
        }
        for(bool rev:{false,true})
            assert(sieve(p,-123,107,budget,0,0,rev,true).sieved==count);
    }
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    toys();
    int move,mandatory,limit,plant;
    Int known;
    while(cin>>move>>mandatory>>limit>>plant>>known){
        Mask base=0;
        for(int j=0;j<mandatory;++j){
            int x;cin>>x;base|=Mask(1)<<x;
        }
        assert(weight(base)==mandatory);
        vector<Panel> panels(9);
        for(auto& p:panels){
            p.read();p.prepare(move,limit,base);
        }
        if(plant){
            Mask mask=base;
            for(auto& p:panels){
                assert(p.sets[mod(known,p.period)]!=INVALID);
                mask=p.trace(known,int(p.events.size()),mask,limit,move);
                assert(mask!=INVALID);
            }
            for(bool rev:{false,true})
                assert(sieve(panels,known,known,limit,move,base,rev).verdict==0);
            cout<<"plant"<<endl;
            continue;
        }
        for(auto& p:panels)cout<<p.allowed<<" ";
        stable_sort(panels.begin(),panels.end(),[](const auto& a,const auto& b){
            return Int(a.allowed)*b.period<Int(b.allowed)*a.period;
        });
        auto x=sieve(panels,LOWER,UPPER,limit,move,base,false);
        auto y=sieve(panels,LOWER,UPPER,limit,move,base,true);
        if(x.verdict==1 || y.verdict==1) {
            assert(x.verdict==y.verdict && x.count==y.count &&
                   x.sieved==y.sieved && x.audit==y.audit);
        }
        cout<<x.verdict<<" "<<x.count<<" "<<x.sieved<<" "<<y.verdict<<" "<<y.count<<" "<<y.sieved<<endl;
    }
}
