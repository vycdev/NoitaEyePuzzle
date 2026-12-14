#define DENSE_LIBRARY
#include "dense.cpp"
// No spacing constraint. A solution may use any independent bank of at least A.
struct Free:Dense{
    bool reverse;
    long long shapes=0,layers=0;
    vector<vector<vector<Mask>>> memo;
    Panel path;
    int seen_size=0;
    void init(Panel deck,Panel msg,int size,bool back){
        reverse=back;setup(deck,msg,size);
        if(back)std::reverse(q.begin(),q.end());
        memo.clear();memo.resize(m,vector<vector<Mask>>(n));
        path.resize(m);seen_size=0;
    }
    void verify(Mask T){
        assert(countbits(T)>=A);
        // The backward calculation resets at the opposite end. Translate its
        // readers to the physical forward reset before checking the reverse edges.
        if(reverse){
            int u=accumulate(path.begin(),path.end()-1,0)%n;
            T=shift(T,u);
        }
        Panel live=B;
        for(int i=0;i<m;i++){
            int t=reverse?m-1-i:i;
            int x=int(find(live.begin(),live.end(),w[i])-live.begin());
            assert(x<n && (T&bit(x)));
            int d=path[reverse?max(0,t-1):min(i,m-2)];
            if(reverse)d=n-d;
            assert(d>0 && d<n);
            for(int r=0;r<n;r++)if(T&bit(r))assert(!(T&bit((r+d)%n)));
            rotate(live.begin(),live.begin()+d,live.end());
        }
        seen_size=countbits(T);
    }
    bool shape(Mask T,Panel S){
        tick();shapes++;
        Mask reachable[151];
        reachable[0]=T;
        for(int t=1;t<m;t++){
            layers++;
            int delta=(q[t]+n-q[t-1])%n;
            Mask next=0;
            if(!reverse){
                for(int d:S)next|=shift(reachable[t-1],d)|shift(reachable[t-1],n-d);
                next=shift(next,delta)&T;
            }else{
                for(Mask cand=T;cand;cand&=cand-1){
                    int y=first(cand);
                    int z=(y+n-delta)%n;
                    for(int d:S)if(reachable[t-1]&(bit((z+d)%n)|bit((z+n-d)%n))){
                        next|=bit(y);break;
                    }
                }
            }
            if(!next)return false;
            reachable[t]=next;
        }
        int x=first(reachable[m-1]);
        for(int i=m-2;i>=0;i--){
            bool got=false;
            for(int d:S){
                for(int v:{d,n-d}){
                    int y=(x+q[i]-q[i+1]+n+v)%n;
                    if(reachable[i]&bit(y)){
                        x=y;path[i]=v;got=true;break;
                    }
                }
                if(got)break;
            }
            assert(got);
        }
        verify(shift(T,(n+q[0]-x)%n));
        return true;
    }
    // For one speed magnitude the free graph is a union of paths. Either
    // greedy direction completes to maximum. Retain the nearest A if possible.
    Mask extend(Mask bank,Mask live,int d){
        if(!reverse){
            while(live && countbits(bank)<A){
                Mask starts=live&~shift(live,d);
                assert(starts);
                for(Mask m=starts;m && countbits(bank)<A;m&=m-1)bank|=bit(first(m));
                live&=~(starts|shift(starts,d));
            }
        }else{
            int x=q[0];
            for(int j=1;j<n && countbits(bank)<A;j++){
                x=(x+n-d)%n;
                if(live&bit(x)){
                    bank|=bit(x);
                    live&=~bit((x+n-d)%n);
                }
            }
        }
        return bank;
    }
    bool visit(int t,int x,int d,Mask T,Mask available){
        auto &past=memo[t][x];
        for(Mask small:past)if((small&T)==small)return false;
        tick();
        if(t+1==m){
            Mask fill=extend(T,available,d);
            if(countbits(fill)<A)return false;
            verify(fill);
            return true;
        }
        for(int v:{d,n-d}){
            probes++;
            int y=(x+q[t+1]-q[t]+2*n-v)%n;
            if(!((T|available)&bit(y)))continue;
            Mask bank=T|bit(y);
            Mask live=available&~(bit(y)|bit((y+d)%n)|bit((n+y-d)%n));
            if(bank!=T && countbits(extend(bank,live,d))<A)continue;
            path[t]=v;
            if(visit(t+1,y,d,bank,live))return true;
        }
        // Forgetting failed states costs only work.
        if(past.size()>=256)past.clear();
        past.push_back(T);
        return false;
    }
    bool one(){
        for(int d=1;d<=n/2;d++){
            for(auto &row:memo)for(auto &cell:row)cell.clear();
            Mask live=full&~(bit(q[0])|bit((q[0]+d)%n)|bit((q[0]+n-d)%n));
            if(visit(0,q[0],d,bit(q[0]),live))return true;
        }
        return false;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,A,k,N,stop;
    while(cin>>n>>A>>k>>N>>stop){
        Panel B(n);for(int &x:B)cin>>x;
        vector<pair<Mask,Panel>> menu(k);
        for(auto &item:menu){
            uint64_t hi,lo;int s;cin>>hi>>lo>>s;
            item.first=(Mask(hi)<<64)|lo;
            item.second.resize(s);
            for(int &x:item.second)cin>>x;
        }
        Free f,b;
        cout<<"[";
        for(int p=0;p<N;p++){
            int m;cin>>m;assert(m>=2 && m<=150);
            Panel w(m);for(int &x:w)cin>>x;
            if(stop==2)continue;
            f.init(B,w,A,false);b.init(B,w,A,true);
            int multi=0,x=0,y=0;
            try{
                for(auto &row:menu){
                    bool a=f.shape(row.first,row.second);
                    bool z=b.shape(row.first,row.second);
                    assert(a==z);
                    if(a){multi=1;break;}
                }
            }catch(Cap&){multi=-1;}
            if(multi==0){
                try{x=f.one();}catch(Cap&){x=-1;}
                try{y=b.one();}catch(Cap&){y=-1;}
                assert(x<0 || y<0 || x==y);
            }else x=y=multi;
            cout<<"["<<x<<","<<y<<","<<multi<<","<<f.seen_size<<","<<b.seen_size<<"],";
            if(stop==1 && !x && !y)stop=2;
        }
        cout<<"["<<f.nodes<<","<<f.probes<<","<<b.nodes<<","<<b.probes<<","<<f.shapes<<","<<f.layers+b.layers<<"]]\n";
    }
}
