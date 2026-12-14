#include "search.hpp"
// Spaces may take a third, independent speed. Readers relative to h=0.
#ifdef TIMING
constexpr bool timing=true;
#else
constexpr bool timing=false;
#endif
struct Separate {
    struct State {
        Mask T=1,diff=1,ds=0,bad=0;
    };
    int n,m,A;
    long long nodes=0,probes=0,extensions=0;
    Mask full;
    Panel path,B,w,q;
    void tick(){
        if(nodes>=5000000 || clock()>1500.*CLOCKS_PER_SEC)throw Cap();
        nodes++;
    }
    void setup(const Panel &deck,const Panel &msg,int a){
        n=deck.size();m=msg.size();B=deck;w=msg;A=a;
        full=bit(n)-1;path.assign(m,0);q.resize(m);
        for(int i=0;i<m;i++)q[i]=int(find(B.begin(),B.end(),w[i])-B.begin());
    }
    Mask shift(Mask x,int r)const{return (x<<r&full)|(x>>(n-r));}
    bool reader(State &z,int x)const{
        if(!x || (z.bad&bit(x)))return false;
        if(!(z.T&bit(x))){
            Mask g=shift(z.T,n-x);
            z.diff|=g;
            for(;g;g&=g-1)z.diff|=bit(n-first(g));
            z.T|=bit(x);z.bad|=shift(z.ds,x);
        }
        return true;
    }
    bool speed(State &z,int d)const{
        if(z.diff&bit(d))return false;
        if(!(z.ds&bit(d))){
            z.ds|=bit(d)|bit(n-d);
            z.bad|=shift(z.T,d)|shift(z.T,n-d);
        }
        return true;
    }
    bool bound(Mask T,Mask bad,Mask ds)const{
        int rem=A-countbits(T);
        if(rem<=0)return true;
        Mask free=full&~(T|bad);
        if(countbits(free)<rem)return false;
        for(Mask rates=ds&(bit(n/2+1)-1);rates;rates&=rates-1){
            int d=first(rates),need=rem;
            Mask live=free;
            while(live && need>0){
                Mask starts=live&~shift(live,d);
                need-=countbits(starts);
                live&=~(starts|shift(starts,d));
            }
            if(need>0)return false;
        }
        return true;
    }
    void check(int x0,Mask T){
        int h=(q[0]+n-x0)%n;
        Mask bank=shift(T,h);
        auto live=B;
        bool space=true;
        assert(countbits(bank)>=A);
        for(int i=0;i<m;i++){
            int x=int(find(live.begin(),live.end(),w[i])-live.begin());
            int d=path[i];
            assert(0<d && d<n && (bank&bit(x)));
            if(x==h){
                assert(!space);
                if(timing && i+1<m)assert(d==path[i-1] || d==path[i+1]);
            }
            else if(!space)assert(d==path[i-1]);
            for(int r=0;r<n;r++)if(bank&bit(r))assert(!(bank&bit((r+d)%n)));
            space=x==h;
            rotate(live.begin(),live.begin()+d,live.end());
        }
    }
    bool finish(State z,int x0){
        tick();extensions++;
        if(countbits(z.T)>=A){check(x0,z.T);return true;}
        if(!bound(z.T,z.bad,z.ds))return false;
        int x=first(full&~(z.T|z.bad));
        State y=z;
        if(!reader(y,x))abort();
        if(finish(y,x0))return true;
        z.bad|=bit(x);
        return finish(z,x0);
    }
};
struct Future:Separate{
    int initial;
    bool from(int s,State z){
        tick();
        if(!bound(z.T,z.bad,z.ds))return false;
        for(Mask choices=full&~z.diff;choices;choices&=choices-1){
            probes++;
            int b=first(choices);
            State y=z;
            int x=(q[s+1]-q[s]+2*n-b)%n;
            if(!speed(y,b) || !reader(y,x))continue;
            path[s]=b;
            if(word(s+1,x,y,timing && b!=path[s-1]?b:0))return true;
        }
        return false;
    }
    bool word(int t,int x,State z,int fixed=0){
        for(Mask choices=(fixed?bit(fixed):full)&~z.diff;choices;choices&=choices-1){
            probes++;
            int d=first(choices);
            State y=z;
            if(!speed(y,d))continue;
            int u=(q[t]-x+n)%n;
            for(int i=t;i<m;i++){
                path[i]=d;
                int r=(q[i]+n-u)%n;
                if(!r){
                    if(i==m-1){
                        if(finish(y,initial))return true;
                    }else if(from(i,y))return true;
                    break;
                }
                if(!reader(y,r))break;
                if(i==m-1 && finish(y,initial))return true;
                u=(u+d)%n;
            }
        }
        return false;
    }
    bool test(){
        for(initial=1;initial<n;initial++)if(word(0,initial,{}))return true;
        return false;
    }
};
struct Past:Separate{
    bool preceding(int t,State z,int fixed=0){
        tick();
        if(!bound(z.T,z.bad,z.ds))return false;
        // Every space must have an ordinary character to its left.
        for(int d=n-1;d>0;d--){
            if(fixed && d!=fixed)continue;
            probes++;
            State y=z;
            if(!speed(y,d))continue;
            if(t==m-1)path[t]=d;
            if(back(t-1,t,0,d,y))return true;
        }
        return false;
    }
    bool back(int start,int t,int xt,int d,State z){
        for(int i=start;i>=0;i--){
            int x=(q[i]-q[t]+n+xt+(t-i)*d)%n;
            if(i<start && i>0){
                probes++;
                int b=(d+n-x)%n;
                State y=z;
                if(speed(y,b)){
                    path[i]=b;
                    if(preceding(i,y,timing && b!=d?b:0))return true;
                }
            }
            if(!reader(z,x))break;
            path[i]=d;
            if(!i && finish(z,x))return true;
        }
        return false;
    }
    bool test(){
        if(m>1 && preceding(m-1,{}))return true;
        for(int d=n-1;d>0;d--)for(int x=1;x<n;x++){
            probes++;
            State z;
            if(speed(z,d) && back(m-1,m-1,x,d,z))return true;
        }
        return false;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,A,N,stop;
    while(cin>>n>>A>>N>>stop){
        Panel B(n);for(int &x:B)cin>>x;
        Future a;Past b;
        cout<<"[";
        for(int p=0;p<N;p++){
            int m;cin>>m;Panel w(m);for(int &x:w)cin>>x;
            if(stop==2)continue;
            a.setup(B,w,A);b.setup(B,w,A);
            int x=-1,y=-1;
            try{x=a.test();}catch(Cap&){}
            try{y=b.test();}catch(Cap&){}
            assert(x<0 || y<0 || x==y);
            cout<<"["<<x<<","<<y<<"],";
            if(stop==1 && !x && !y)stop=2;
        }
        cout<<"["<<a.nodes<<","<<a.probes<<","<<a.extensions<<","<<b.nodes<<","<<b.probes<<","<<b.extensions<<"]]\n";
    }
}
