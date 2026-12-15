#include "streams.hpp"
#include <cstring>
// The timing bit can be unrelated to the chosen column. A fixed
// count path works exactly when no letter exceeds the width.
using Set=__uint128_t;
inline int leftmost(Bits w){return __builtin_ctzll(w);}
inline int rightmost(Bits w){return 63-__builtin_clzll(w);}
inline Set colbit(int x){return Set(1)<<x;}
struct Split {
    const Observation &z;
    int k;
    Timer timer;
    I nodes=0,tracks=0;
    const U *w;
    int groups,order[30],count[64];
    Bits occ[30],at[64][82]{};
    Split(const Observation &z,int k,Timer tm):z(z),k(k),timer(tm){
        for(int t=0;t<z.n;t++)for(int a=0;a<=t;a++)at[t][z.x[t][a]]|=bit(a);
    }
    bool check(Bits chosen){
        int next[64]={};
        Set names[30]={};
        int need=0;
        for(int t=z.n-1;t>=0;t--){
            if(chosen&bit(t))need=count[t];
            next[t]=need;
            need=max(0,need-1);
        }
        for(int t=0;t<z.n;t++){
            if(t)next[t]=max(next[t],next[t-1]);
            assert(t?next[t]-next[t-1]<=1:next[t]==0);
            if(chosen&bit(t))assert(next[t]==count[t]);
            names[w[t]]|=colbit(z.x[t][next[t]]);
        }
        for(Set v:names)assert(__builtin_popcountll(v)+__builtin_popcountll(v>>64)<=k);
        return true;
    }
    void visit(){if((++nodes&1048575)==0)timer.check();}
    // A. Insert each selected point into the chronological chain.
    // Once k columns have appeared, use their lists of counts.
    bool insert(int h,Bits rest,Bits fixed,Set seen,int left){
        visit();
        if(!rest){
            ++tracks;
            if(++h==groups)return check(fixed);
            rest=occ[order[h]];seen=0;left=k;
        }
        int t=leftmost(rest);
        Bits prior=(bit(t)-1)&fixed,after=fixed&~through(t);
        int i=prior?rightmost(prior):0;
        int a=prior?count[i]:0,b=a+t-i;
        if(after){
            int j=leftmost(after);
            a=max(a,count[j]+t-j);b=min(b,count[j]);
        }
        Bits domain=through(b)&(~Bits(0)<<a);
        if(!left){
            Bits available=0;
            for(Set v=seen;v;v&=v-1){
                int x=Bits(v)?leftmost(v):64+leftmost(v>>64);
                available|=at[t][x];
            }
            domain&=available;
        }
        for(;domain;domain&=domain-1){
            int n=leftmost(domain);
            count[t]=n;
            Set val=colbit(z.x[t][n]);
            if(insert(h,rest^bit(t),fixed|bit(t),seen|val,left-!(seen&val)))return true;
        }
        return false;
    }
    // B. Maintain lower and upper envelopes of complete groups.
    // Bind new columns on first use. When the alphabet is full,
    // enumerate the remaining visits right-to-left with a forward
    // reachable-count test for each one.
    struct Bands{U lo[64],hi[64];};
    bool bind(int h,const Bands &b,Bits fixed){
        ++tracks;
        int t=leftmost(occ[order[h]]);
        Bands next=b;
        for(Bits work=occ[order[h]];work;work&=work-1){
            t=leftmost(work);
            next.lo[t]=next.hi[t]=count[t];
        }
        for(int i=1;i<z.n;i++){
            next.lo[i]=max(next.lo[i],next.lo[i-1]);
            next.hi[i]=min(int(next.hi[i]),next.hi[i-1]+1);
        }
        for(int i=z.n-2;i>=0;i--){
            next.lo[i]=max(int(next.lo[i]),next.lo[i+1]-1);
            next.hi[i]=min(next.hi[i],next.hi[i+1]);
        }
        fixed|=occ[order[h]];
        if(++h==groups)return check(fixed);
        int x[3];
        return assign(h,bits(h),next,fixed,0,0,x,0);
    }
    Bits bits(int h)const{return occ[order[h]];}
    bool reverse(int h,Bits rest,const Bands &b,Bits fixed,int t,int a,const Bits *reach){
        visit();
        if(!rest)return bind(h,b,fixed);
        int j=rightmost(rest);
        Bits possible=reach[j]&through(a)&(~Bits(0)<<max(0,a+j-t));
        while(possible){
            int v=rightmost(possible);possible^=bit(v);
            count[j]=v;
            if(reverse(h,rest^bit(j),b,fixed,j,v,reach))return true;
        }
        return false;
    }
    bool finish(int h,Bits rest,const Bands &b,Bits fixed,int t,int a,const int *names){
        Bits reach[64],active=bit(a);
        for(Bits work=rest;work;work&=work-1){
            int j=leftmost(work);
            int gap=j-t;
            for(int d=1;gap>0;d*=2){
                int step=min(d,gap);
                active|=active<<step;gap-=step;
            }
            Bits allowed=0;
            for(int i=0;i<k;i++)allowed|=at[j][names[i]];
            active&=allowed&through(b.hi[j])&(~Bits(0)<<b.lo[j]);
            if(!active)return false;
            reach[j]=active;
            t=j;
        }
        return last_visit(h,rest,b,fixed,reach);
    }
    // At the last visit there is no boundary count at time 63.
    bool last_visit(int h,Bits rest,const Bands &b,Bits fixed,const Bits *reach){
        int j=rightmost(rest);
        for(Bits live=reach[j];live;live&=live-1){
            count[j]=leftmost(live);
            if(reverse(h,rest^bit(j),b,fixed,j,count[j],reach))return true;
        }
        return false;
    }
    bool assign(int h,Bits rest,const Bands &b,Bits fixed,int prev,int a,int *names,int used){
        visit();
        if(!rest)return bind(h,b,fixed);
        if(used==k)return finish(h,rest,b,fixed,prev,a,names);
        int t=leftmost(rest);
        int low=max(a,int(b.lo[t])),high=min(a+t-prev,int(b.hi[t]));
        for(int v=high;v>=low;v--){
            int x=z.x[t][v],j=0;
            while(j<used&&names[j]!=x)j++;
            names[j]=x;
            count[t]=v;
            if(assign(h,rest^bit(t),b,fixed,t,v,names,used+(j==used)))return true;
        }
        return false;
    }
    bool run(const U *word,bool alt){
        w=word;
        fill(occ,occ+30,0);
        for(int i=0;i<z.n;i++)occ[w[i]]|=bit(i);
        groups=0;
        for(int c=0;c<30;c++)if(__builtin_popcountll(occ[c])>k)order[groups++]=c;
        if(!groups)return check(0);
        sort(order,order+groups,[&](int a,int b){
            int f=__builtin_popcountll(occ[a])-__builtin_popcountll(occ[b]);
            if(f)return f>0;
            return alt?leftmost(occ[a])<leftmost(occ[b]):rightmost(occ[a])<rightmost(occ[b]);
        });
        if(!alt)return insert(0,bits(0),0,0,k);
        Bands b{};iota(b.hi,b.hi+64,0);
        int names[3];
        return assign(0,bits(0),b,0,0,0,names,0);
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==3);
    Timer tm{325};
    bool alt=string(argv[1])=="B";
    ofstream log(argv[2],ios::binary);
    map<int,Stream> streams;
    int size,num,ncells,n;
    while(cin>>size>>num>>ncells>>n){
        Text book(size);vector<int> idx(num);
        for(auto &c:book){int v;cin>>v;c=v;}
        for(auto &i:idx){cin>>i;assert(i+n<=size);}
        while(ncells--){
            string tag;int stop,dir,k;
            cin>>tag>>stop>>dir>>k;
            Text y(n);
            for(auto &v:y){int c;cin>>c;v=c;}
            assert(cin && k>=1&&k<=3);
            streams.try_emplace(stop,alt,stop,64);
            Observation z(streams.at(stop),dir,y);
            Split r(z,k,tm);
            int passed=0;
            try{
                for(int i:idx){
                    bool ok=r.run(book.data()+i,alt);
                    passed+=ok;log.put(ok);
                }
                tm.check();
            }catch(runtime_error &e){cerr<<e.what()<<endl;return 2;}
            cout<<tag<<' '<<idx.size()<<' '<<passed<<' '<<r.nodes<<' '<<r.tracks<<' '<<seconds()<<endl;
        }
    }
    assert(cin.eof()&&log);
}
