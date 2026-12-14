#include "search.hpp"
// Two unsigned magnitudes, all four signs, no safety rule or space syntax.
struct Width{
    int n,m,A,h;
    long long nodes=0,probes=0;
    Panel B,q,w,path;
    void tick(){
        if(nodes>=5000000 || clock()>1500.*CLOCKS_PER_SEC)throw Cap();
        nodes++;
    }
    void setup(const Panel &deck,const Panel &c,int a){
        n=deck.size();m=c.size();A=a;
        B=deck;w=c;path.resize(m);q.resize(m);
        for(int i=0;i<m;i++)q[i]=int(find(B.begin(),B.end(),w[i])-B.begin());
    }
    void check(bool backwards){
        auto live=B;
        Mask T=bit(h),D=0;
        for(int i=0;i<m;i++){
            int t=backwards?m-1-i:i;
            int x=int(find(live.begin(),live.end(),w[t])-live.begin());
            int d=path[t];
            assert(x<n && 0<d && d<n && (!t || x==h || path[t-1]==d));
            D|=bit(min(d,n-d));T|=bit(x);
            if(backwards && t)d=n-path[t-1];
            rotate(live.begin(),live.begin()+d,live.end());
        }
        assert(countbits(D)<=2 && countbits(T)<=A);
    }
};
struct Lazy:Width{
    bool step(int t,int angle,Mask T,Mask allowed){
        tick();
        Mask choices=countbits(allowed)<4 ? (bit(n)-2) : allowed;
        for(;choices;choices&=choices-1){
            probes++;
            int d=first(choices),u=angle;
            Mask bank=T;
            for(int i=t;i<m;i++){
                path[i]=d;
                if(i==m-1){check(false);return true;}
                u=(u+d)%n;
                int x=(q[i+1]+n-u)%n;
                bank|=bit(x);
                if(countbits(bank)>A)break;
                if(x==h){
                    if(step(i+1,u,bank,allowed|bit(d)|bit(n-d)))return true;
                    break;
                }
            }
        }
        return false;
    }
    bool test(const Panel &deck,const Panel &c,int a){
        setup(deck,c,a);
        for(h=0;h<n;h++)if(step(0,0,bit(h)|bit(q[0]),0))return true;
        return false;
    }
};
struct Pairs:Width{
    struct Chunk{int left;Mask relative;};
    vector<vector<Chunk>> table;
    array<int,4> rates;
    bool visit(int t,Mask T){
        tick();
        for(int d:rates){
            probes++;
            auto &a=table[t][d];
            Mask bank=T|a.relative;
            if(countbits(bank)>A)continue;
            fill(path.begin()+max(0,a.left),path.begin()+t,d);
            if(a.left<=0){
                path[m-1]=m>1?path[m-2]:d;
                check(true);
                return true;
            }
            if(visit(a.left,bank))return true;
        }
        return false;
    }
    bool test(const Panel &deck,const Panel &c,int a){
        setup(deck,c,a);
        table.assign(m,vector<Chunk>(n));
        for(int t=0;t<m;t++)for(int d=1;d<n;d++){
            Mask relative=1;int i=t;
            while(i>0){
                i--;
                int x=(q[i]-q[t]+n+d*(t-i))%n;
                if(!x)break;
                relative|=bit(x);
            }
            table[t][d]={i,relative};
        }
        for(int b=2;b<=n/2;b++)for(int a=1;a<b;a++){
            rates={a,n-a,b,n-b};
            for(h=0;h<n;h++){
                if(q[m-1]==h){
                    if(visit(m-1,1))return true;
                    continue;
                }
                tick();
                for(int d:rates){
                    probes++;
                    Mask relative=1;
                    int i=m-1;
                    while(i>=0){
                        int x=(q[i]-h+n+(m-1-i)*d)%n;
                        if(!x)break;
                        relative|=bit(x);
                        if(countbits(relative)>A)break;
                        i--;
                    }
                    if(countbits(relative)>A)continue;
                    fill(path.begin()+max(0,i),path.end(),d);
                    if(i<=0){check(true);return true;}
                    if(visit(i,relative))return true;
                }
            }
        }
        return false;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,a,N,stop;
    while(cin>>n>>a>>N>>stop){
        Panel deck(n);
        for(int &x:deck)cin>>x;
        Lazy l;Pairs r;
        cout<<"[";
        for(int i=0;i<N;i++){
            int m;cin>>m;
            Panel w(m);
            for(int &x:w)cin>>x;
            if(stop==2)continue;
            int x=-1,y=-1;
            try{x=l.test(deck,w,a);}catch(Cap&){}
            try{y=r.test(deck,w,a);}catch(Cap&){}
            assert(x<0 || y<0 || x==y);
            cout<<"["<<x<<","<<y<<"],";
            if(stop==1 && !x && !y)stop=2;
        }
        cout<<"["<<l.nodes<<","<<l.probes<<","<<r.nodes<<","<<r.probes<<"]]\n";
    }
}
