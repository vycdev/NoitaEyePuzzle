#include "search.hpp"
// Safety with an unrestricted boundary channel and at least one intervening
// event between changes. Each candidate set allows both signs of every step.
struct Dense {
    int n,m,A;
    long long nodes=0,probes=0,completion=0;
    Mask full,ds,edges[83];
    Panel B,q,w,steps,D;
    void tick(){
        if(nodes>=5000000 || clock()>1500.*CLOCKS_PER_SEC)throw Cap();
        nodes++;
    }
    Mask shift(Mask x,int i)const{return ((x<<i)&full)|(x>>(n-i));}
    void setup(Panel deck,Panel msg,int size){
        n=deck.size();m=msg.size();A=size;
        B=deck;w=msg;full=bit(n)-1;steps.resize(m);q.resize(m);
        for(int t=0;t<m;t++)q[t]=int(find(B.begin(),B.end(),w[t])-B.begin());
    }
    void support(Panel S){
        D=S;ds=0;
        for(int d:S)ds|=bit(d)|bit(n-d);
        for(int i=0;i<n;i++)edges[i]=shift(ds,i);
    }
    void replay(Mask bank,bool back){
        assert(countbits(bank)==A);
        Panel live=B;bool prev=false;
        for(int i=0;i<m;i++){
            int t=back?m-1-i:i,d=steps[t];
            assert(d>0 && d<n);
            int x=int(find(live.begin(),live.end(),w[t])-live.begin());
            assert(x<n && (bank&bit(x)));
            bool change=t && d!=steps[t-1];
            assert(!change || !prev);
            for(int r=0;r<n;r++)if(bit(r)&bank)assert(!(bank&bit((r+d)%n)));
            prev=change;
            if(back && t)d=n-steps[t-1];
            rotate(live.begin(),live.begin()+d,live.end());
        }
    }
};
struct Forward:Dense {
    // Compute the exact path upper bound separately for each generator.
    bool enough(Mask free,int need)const{
        if(need<0 || countbits(free)<need)return false;
        for(int d:D){
            Mask live=free;
            int rem=need;
            while(rem>0 && live){
                Mask starts=live&~shift(live,d);
                assert(starts);
                rem-=countbits(starts);
                live&=~(starts|shift(starts,d));
            }
            if(rem>0)return false;
        }
        return true;
    }
    bool complete(Mask T,Mask available){
        tick();completion++;
        int need=A-countbits(T);
        if(!need){replay(T,false);return true;}
        if(!enough(available,need))return false;
        int degree=n,x=-1;
        for(Mask sites=available;sites;sites&=sites-1){
            int i=first(sites),v=countbits(available&edges[i]);
            if(v<degree){degree=v;x=i;if(degree<=1)break;}
        }
        available^=bit(x);
        return complete(T|bit(x),available&~edges[x]) ||
               (degree>1 && complete(T,available));
    }
    bool search(int t,int angle,int prev,Mask T,Mask free){
        tick();
        for(Mask opts=ds&~bit(prev);opts;opts&=opts-1){
            int d=first(opts);
            probes++;
            Mask bank=T,live=free;
            steps[t]=d;
            int u=angle;
            for(int i=t+1;i<m;i++){
                u=(u+d)%n;
                int x=(q[i]+n-u)%n;
                if(!(bank&bit(x))){
                    if(!(live&bit(x)))break;
                    bank|=bit(x);
                    live&=~(edges[x]|bit(x));
                    if(!enough(live,A-countbits(bank)))break;
                }
                steps[i]=d;
                if(i==m-1){
                    if(complete(bank,live))return true;
                }else if(!t || i>=t+2){
                    if(search(i,u,d,bank,live))return true;
                    steps[i]=d;
                }
            }
        }
        return false;
    }
    bool test(){
        return search(0,0,0,bit(q[0]),full&~(bit(q[0])|edges[q[0]]));
    }
};
struct Reverse:Dense {
    // Reindex free vertices in d-cycle order. A maximum matching of each
    // residual path forces that many unchosen vertices.
    int order[42][83];
    bool possible(Mask available,int need)const{
        if(need<0 || countbits(available)<need)return false;
        for(int d:D){
            int upper=countbits(available);
            // q[m-1] is the forced root, hence never available.
            bool unmatched=false;
            for(int j=1;j<n;j++){
                if(!(available&bit(order[d][j])))unmatched=false;
                else if(unmatched){
                    if(--upper<need)return false;
                    unmatched=false;
                }else unmatched=true;
            }
        }
        return true;
    }
    bool finish(Mask T,Mask free){
        tick();completion++;
        if(countbits(T)==A){
            steps[m-1]=steps[m-2];
            replay(T,true);return true;
        }
        if(!possible(free,A-countbits(T)))return false;
        int v=first(free);
        return finish(T|bit(v),free&~(edges[v]|bit(v))) ||
               finish(T,free&~bit(v));
    }
    bool suffix(int t,int r,int prev,Mask T,Mask blocked){
        tick();
        for(int d=n-1;d>0;d--)if((ds&bit(d)) && d!=prev){
            probes++;
            Mask bank=T,bad=blocked;
            for(int i=t-1;i>=0;i--){
                int x=(q[i]-q[t]+r+n+d*(t-i))%n;
                if(bad&bit(x))break;
                if(!(bank&bit(x))){
                    bank|=bit(x);
                    bad|=edges[x];
                    if(!possible(full&~(bank|bad),A-countbits(bank)))break;
                }
                steps[i]=d;
                if(!i){
                    if(finish(bank,full&~(bank|bad)))return true;
                }else if((!prev||t-i>=2) && suffix(i,x,d,bank,bad))return true;
            }
        }
        return false;
    }
    bool test(){
        for(int d:D)for(int j=0;j<n;j++)order[d][j]=(q.back()+j*d)%n;
        return suffix(m-1,q.back(),0,bit(q.back()),edges[q.back()]);
    }
};
#ifndef DENSE_LIBRARY
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,a,N,K,stop;
    while(cin>>n>>a>>N>>K>>stop){
        Panel deck(n);
        for(int &x:deck)cin>>x;
        Packet supports(K);
        for(auto &s:supports){
            int l;cin>>l;s.resize(l);for(int &d:s)cin>>d;
        }
        Forward f;Reverse b;
        cout<<"[";
        for(int i=0;i<N;i++){
            int m;cin>>m;
            Panel w(m);for(int &x:w)cin>>x;
            if(stop==2)continue;
            f.setup(deck,w,a);b.setup(deck,w,a);
            int x=0,y=0;
            try{
                for(auto &s:supports){f.support(s);if(f.test()){x=1;break;}}
            }catch(Cap&){x=-1;}
            try{
                for(auto &s:supports){b.support(s);if(b.test()){y=1;break;}}
            }catch(Cap&){y=-1;}
            assert(x<0 || y<0 || x==y);
            cout<<"["<<x<<","<<y<<"],";
            if(stop==1 && !x && !y)stop=2;
        }
        cout<<"["<<f.nodes<<","<<f.probes<<","<<f.completion<<","<<b.nodes<<","<<b.probes<<","<<b.completion<<"]]\n";
    }
}
#endif
