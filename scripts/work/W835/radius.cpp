#include "core.hpp"
#include <limits>
#include <functional>
using Mask=uint64_t;
constexpr int K=3;
constexpr int Width=24;

// Drop an endpoint of a disagreeing pair. No other omission can repair it.
bool cover(const U *x,const U *y,int k,Mask left) {
    U names[30]={},slots[83]={};
    for(Mask live=left;live;live&=live-1) {
        int i=__builtin_ctzll(live);
        int a=names[x[i]],b=slots[y[i]];
        int u=a && y[a-1]!=y[i]?a:(b && x[b-1]!=x[i]?b:0);
        if(u) {
            if(!k)return false;
            return cover(x,y,k-1,left^(Mask(1)<<i)) ||
                   cover(x,y,k-1,left^(Mask(1)<<(u-1)));
        }
        names[x[i]]=slots[y[i]]=i+1;
    }
    return true;
}
bool match(const U *x,const U *y,int n,int k){
    // Hungarian on the full co-occurrence matrix including unused names.
    // Negated weights make this a minimum-cost problem.
    int ids[83]={},m=0;
    int a[31][31]={},p[31]={},way[31]={},u[31]={},v[31]={};
    for(int t=0;t<n;++t){
        int &id=ids[y[t]];
        if(!id)id=++m;
        assert(m<=30);
        --a[x[t]+1][id];
    }
    for(int t=0;t<n;++t)m=max(m,x[t]+1);
    for(int i=1;i<=m;++i){
        p[0]=i;
        int j0=0,mn[31];
        fill(mn,mn+31,10000);
        bool seen[31]={};
        do {
            seen[j0]=true;
            int i0=p[j0],delta=10000,j1=0;
            for(int j=1;j<=m;++j)if(!seen[j]){
                int cur=a[i0][j]-u[i0]-v[j];
                if(cur<mn[j]){mn[j]=cur;way[j]=j0;}
                if(mn[j]<delta){delta=mn[j];j1=j;}
            }
            for(int j=0;j<=m;++j){
                if(seen[j]){u[p[j]]+=delta;v[j]-=delta;}
                else mn[j]-=delta;
            }
            j0=j1;
        }while(p[j0]!=0);
        do{
            int j1=way[j0];
            p[j0]=p[j1];
            j0=j1;
        }while(j0);
    }
    return n-v[0]<=k;
}
void small(){
    I checked=0;
    int yes[4]={};
    for(int n=1;n<=5;++n){
        int N=1;
        for(int i=0;i<n;++i)N*=3;
        for(int a=0;a<N;++a)for(int b=0;b<N;++b) {
            U x[5],y[5];
            for(int i=0,j=a,k=b;i<n;++i,j/=3,k/=3){x[i]=j%3;y[i]=k%3+1;}
            int d=n,letters[]={1,2,3};
            do{
                int c=0;
                for(int i=0;i<n;++i)c+=letters[x[i]]!=y[i];
                d=min(d,c);
            }while(next_permutation(letters,letters+3));
            for(int k=0;k<=K;++k){
                assert(cover(x,y,k,(1u<<n)-1)==(d<=k));
                assert(match(x,y,n,k)==(d<=k));
                yes[k]+=d<=k;++checked;
            }
        }
    }
    cout<<"small "<<checked;
    for(int a:yes)cout<<" "<<a;
    cout<<endl;
}

struct Source {
    struct Start {int off,c;};
    Text book;
    vector<int> starts;
    vector<Start> candidates[65];
    int width;
    Source(string file,int space):book(readtext(file)),width(space+1) {
        for(int i=0;i+64<=int(book.size());++i)if(!i || book[i-1]==space){
            starts.push_back(i);
            unsigned seen=0;
            for(int t=1;t<=64;++t) {
                seen|=1u<<book[i+t-1];
                int n=__builtin_popcount(seen);
                if(n>=Width-K)candidates[t].push_back({i,n});
            }
        }
    }
};
struct Counts {
    Budget b{};
    I candidates=0,passed=0,overflow=0,stops=0;
    array<I,65> hist{};
    uint64_t hash=0;
    set<int> offsets;
    void equal(const Counts &o)const{
        assert(tie(b.visits,candidates,passed,overflow,stops,hist,hash,offsets)==
               tie(o.b.visits,o.candidates,o.passed,o.overflow,o.stops,o.hist,o.hash,o.offsets));
    }
};
using Subset=vector<int>;
struct Passage {
    const Source &src;
    const Model &m;
    const Text &wire;
    const vector<I> &jumps;
    const Deck *prescribed;
    int known=-1;
    int first[83]={},bits[83]={},num=0;
    U ranks[64]={},rep[64]={},initial[64]={};
    Counts c{};
    template<bool reverse> bool accept(int off,int t,int letters,int d){
        const U *txt=&src.book[off];
        if constexpr(!reverse){
            // Exactly d-K source names leaves no spare reader class that
            // could cover two source names at a cost of K omissions.
            if(letters==d-K)for(int i=0;i<num;++i)
                if(txt[rep[i]]!=txt[initial[i]])return false;
            return cover(txt,ranks,K,~Mask(0)>>(64-t));
        }else{
            // The number of distinct (name,slot) pairs must fall to at
            // most min(letters,d) by deleting <= K individual positions.
            int slack=K+min(letters,d)-d;
            if(slack<0)return false;
            for(int i=num-1;i>=0;--i){
                int j=rep[i];
                if(txt[j]==txt[initial[i]])continue;
                bool seen=false;
                for(int h=0;h<i;++h)if(ranks[rep[h]]==ranks[j] && txt[j]==txt[rep[h]]){seen=true;break;}
                if(!seen && --slack<0)return false;
            }
            return match(txt,ranks,t,K);
        }
    }
    template<bool reverse,class State>
    void visit(const State &state,I s,int t,int d,const Subset *prior){
        Subset live;
        if(!prior && (d==Width || t==64)){
            ++c.stops;
            ++c.hist[t];
            auto consider=[&](int i,int letters){
                ++c.candidates;
                if(accept<reverse>(i,t,letters,d))live.push_back(i);
            };
            if(d==Width){
                for(auto a:src.candidates[t])consider(a.off,a.c);
            }else{
                for(int i:src.starts){unsigned mask=0; for(int j=0;j<t;++j)mask|=1u<<src.book[i+j]; consider(i,__builtin_popcount(mask));}
            }
        }else if(prior){
            for(int i:*prior){
                ++c.candidates;
                const U *txt=&src.book[i];
                bool ok=reverse?match(txt,ranks,t,K):cover(txt,ranks,K,~Mask(0)>>(64-t));
                if(ok)live.push_back(i);
            }
        }
        if(prior || d==Width || t==64){
            if(live.empty())return;
            c.passed+=live.size();
            for(int i:live)c.hash=c.hash*1099511628211ULL+i+1;
            prior=&live;
            if(t==64){
                c.offsets.insert(live.begin(),live.end());
                return;
            }
        }
        int r;
        if constexpr(reverse)r=state.pos[wire[t]];
        else r=find(state.begin(),state.end(),wire[t])-state.begin();
        assert(r>0 && r<83);
        int old=first[r];
        if(!old && d==src.width){++c.overflow;return;}
        ranks[t]=r;
        if(old){
            rep[num]=t;
            initial[num++]=old-1;
        }else first[r]=t+1;
        int lo=prescribed?(*prescribed)[r]:(old?bits[r]:0);
        for(int e=lo;e<=((prescribed||old)?lo:1);++e) {
            bits[r]=e;
            c.b.visit();
            c.hash=c.hash*1099511628211ULL+2*r+e;
            State a=state;
            I next=s;
            if constexpr(reverse){
                a.step(r,e,83,m.extra,jumps);
                next=jumps[a.spent];
            }else m.move(a,next,r,e);
            c.hash=c.hash*1099511628211ULL+next;
            visit<reverse>(a,next,t+1,d+!old,prior);
        }
        if(old)--num;else first[r]=0;
    }
    void run(bool reverse){
        if(reverse)visit<true>(Inverse(m.deck),m.seed,0,0,nullptr);
        else visit<false>(m.deck,m.seed,0,0,nullptr);
        if(prescribed)assert(c.offsets.count(known));
    }
};
int main(){
    string tag,file;
    int space,trials,control;
    cin>>control;
    if(control)small();
    double total[2]={};
    while(cin>>file>>space>>trials) {
        Source src(file,space);
        while(trials--){
            Model m{};m.n=83;
            int off;
            cin>>tag>>m.seed>>m.extra>>off;
            for(auto &c:m.deck){int j;cin>>j;c=j;}
            Text wire(64);
            for(auto &c:wire){int j;cin>>j;c=j;}
            Deck e{};
            if(control)for(auto &c:e){int j;cin>>j;c=j;}
            assert(cin);
            auto js=jump_table(m.seed,83,64);
            Passage x{src,m,wire,js,control?&e:nullptr,off};
            Passage y{src,m,wire,js,control?&e:nullptr,off};
            Times time;
            x.run(false);time.add(time.a);
            y.run(true);time.add(time.b);
            x.c.equal(y.c);
            auto &a=x.c;
            cout<<tag<<" "<<a.b.visits<<" "<<a.stops<<" "<<a.candidates<<" "<<a.passed
                <<" "<<a.overflow<<" "<<a.offsets.size()<<" "<<a.hash<<" "<<time.a<<" "<<time.b;
            for(I h:a.hist)cout<<" "<<h;
            cout<<endl;
            total[0]+=time.a;total[1]+=time.b;
            if(max(total[0],total[1])>=580)return 0;
        }
    }
}
