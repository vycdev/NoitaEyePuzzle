#include "search.hpp"
// At most k distinct slots may change speed, optionally. No adjacent changes.
// Only internal events are relevant. Constant speed at both ends is free.
struct Switch {
    int n,m,k;
    Panel deck,c,path,q;
    Mask full;
    long long nodes=0,probes=0;
    int depth=0;
    void tick(){
        if(nodes>=5000000 || clock()>1500.*CLOCKS_PER_SEC)throw Cap();
        nodes++;
    }
    void verify(bool reverse){
        auto live=deck;
        Mask T=0,marks=0;
        bool last=false;
        for(int i=0;i<m;i++){
            int t=reverse?m-1-i:i;
            int x=int(find(live.begin(),live.end(),c[t])-live.begin());
            int d=path[t];
            assert(x<n && d>0 && d<n);
            T|=bit(x);
            bool change=t>0 && d!=path[t-1];
            if(change)marks|=bit(x);
            assert(!(change&&last));last=change;
            if(reverse && t)d=n-path[t-1];
            rotate(live.begin(),live.begin()+d,live.end());
        }
        assert(countbits(marks)<=k);
        for(int x=0;x<n;x++)if(bit(x)&T)
            for(int d:path)assert(!(T&bit((x+d)%n)));
    }
    void setup(Panel B,Panel w,int K){
        n=B.size();m=w.size();k=K;deck=B;c=w;
        full=bit(n)-1;depth=0;path.resize(m);q.resize(m);
    }
};
struct Scan:Switch{
    Mask rot(Mask mask,int d)const{return ((mask<<d)&full)|(mask>>(n-d));}
    bool next(int t,int u,int prev,Mask T,Mask bad,Mask ds,Mask marks,Mask banned){
        tick();
        for(Mask choices=full&~(banned|bit(prev)|1);choices;choices&=choices-1){
            probes++;
            int d=first(choices),v=u;
            path[t]=d;
            Mask used=ds|bit(d)|bit(n-d);
            Mask blocked=bad|rot(T,d)|rot(T,n-d),bank=T,exclude=banned;
            for(int i=t+1;i<m;i++){
                v=(v+d)%n;
                int x=(q[i]+n-v)%n;
                if(blocked&bit(x))break;
                if(!(bank&bit(x))){
                    Mask diff=rot(bank,n-x);
                    exclude|=diff;
                    for(;diff;diff&=diff-1)exclude|=bit(n-first(diff));
                    bank|=bit(x);
                    blocked|=rot(used,x);
                }
                depth=max(depth,i+1);path[i]=d;
                if(i==m-1){verify(false);return true;}
                Mask add=marks|bit(x);
                if((!t||i>t+1) && countbits(add)<=k &&
                    next(i,v,d,bank,blocked,used,add,exclude))return true;
                path[i]=d;
            }
        }
        return false;
    }
    bool test(Panel B,Panel w,int K){
        setup(B,w,K);
        Panel pos(n);
        for(int i=0;i<n;i++)pos[B[i]]=i;
        for(int i=0;i<m;i++)q[i]=pos[c[i]];
        if(m==1)return true;
        return next(0,0,0,bit(q[0]),0,0,0,0);
    }
};
struct Chunks:Switch{
    // Build the relative readers of each maximal safe stretch ending at t,
    // travelling right-to-left. Offsets from the rightmost reader suffice.
    vector<vector<Panel>> chunks;
    bool solve(int t,int root,int prev,Mask T,Mask marks,Mask speeds,Mask banned){
        tick();
        for(int d=n-1;d>=1;d--){
            if(d==prev || banned&bit(d))continue;
            probes++;
            auto &w=chunks[t][d];
            Mask ds=speeds|bit(d)|bit(n-d),bank=T,ex=banned;
            int i=t;
            for(int a:w){
                i--;
                int x=(a+root)%n;
                if(!(bank&bit(x))){
                    Mask diff=(bank>>x)|((bank&(bit(x)-1))<<(n-x));
                    if(diff&ds)break;
                    ex|=diff;
                    for(;diff;diff&=diff-1)ex|=bit(n-first(diff));
                    bank|=bit(x);
                }
                path[i]=d;
                depth=max(depth,m-i);
                if(!i){path[m-1]=path[m-2];verify(true);return true;}
                if(prev && t==i+1)continue;
                if(!(marks&bit(x)) && countbits(marks)==k)continue;
                if(solve(i,x,d,bank,marks|bit(x),ds,ex))return true;
            }
        }
        return false;
    }
    bool test(Panel B,Panel w,int K){
        setup(B,w,K);
        for(int i=0;i<m;i++)q[i]=int(find(B.begin(),B.end(),w[i])-B.begin());
        if(m==1)return true;
        chunks.assign(m,vector<Panel>(n));
        for(int t=1;t<m;t++)for(int d=1;d<n;d++){
            Mask seen=1;
            for(int i=t-1;i>=0;i--){
                int a=(q[i]-q[t]+(t-i)*d+n)%n;
                if(seen&(bit((a+d)%n)|bit((a-d+n)%n)))break;
                seen|=bit(a);
                chunks[t][d].push_back(a);
            }
        }
        return solve(m-1,q[m-1],0,bit(q[m-1]),0,0,0);
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,k,N;
    while(cin>>n>>k>>N){
        Panel deck(n);
        for(int &x:deck)cin>>x;
        Scan a;Chunks b;
        cout<<"[";
        for(int i=0;i<N;i++){
            int m;cin>>m;
            Panel w(m);
            for(int &x:w)cin>>x;
            int x=-1,y=-1;
            try{x=a.test(deck,w,k);}catch(Cap&){}
            try{y=b.test(deck,w,k);}catch(Cap&){}
            assert(x<0 || y<0 || x==y);
            cout<<"["<<x<<","<<y<<","<<a.depth<<","<<b.depth<<"],";
        }
        cout<<"["<<a.nodes<<","<<a.probes<<","<<b.nodes<<","<<b.probes<<"]]\n";
    }
}
