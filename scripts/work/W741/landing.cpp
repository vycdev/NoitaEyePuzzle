#include "search.hpp"
// Feasibility with safety only on realized (reader,speed) pairs.
// The ordinary bank U and the set of occupied landings V must be disjoint.
#ifdef INCLUDE_SPACE
constexpr bool protect=true;
#else
constexpr bool protect=false;
#endif
struct Budget {
    long long nodes=0,probes=0;
    void tick(){
        if(nodes>=5000000 || clock()>1500.*CLOCKS_PER_SEC)throw Cap();
        nodes++;
    }
};
struct Prefix:Budget {
    struct Move {
        int end,speed,length;
        Mask U,V;
    };
    Panel B,w,q,path;
    vector<vector<Move>> arcs;
    int m,n,best;
    void check(int h,int length){
        if(length<=best)return;
        Panel live=B;
        bool space=false;
        Mask U=protect?bit(h):0,V=0;
        for(int i=0;i<length;i++){
            int r=int(find(live.begin(),live.end(),w[i])-live.begin());
            int d=path[i];
            assert(0<d && d<n && r<n && (!i||r==h||d==path[i-1]));
            assert(!space || r!=h);
            space=(r==h);
            if(protect && space && i+1==length){
                // Terminal space: choose any slot outside all readers.
                int target=first((bit(n)-1)&~U);
                d=(h+n-target)%n;
            }
            if(!space)U|=bit(r);
            rotate(live.begin(),live.begin()+d,live.end());
            if(protect||!space)V|=bit(int(find(live.begin(),live.end(),w[i])-live.begin()));
        }
        assert(!(U&V));
        best=length;
    }
    void join(int anchor,Mask U,Mask V,int h){
        tick();
        if(anchor+1==m){check(h,m);return;}
        for(auto &a:arcs[anchor]){
            probes++;
            if(protect && (bit(n-a.speed)&U))continue;
            if((a.U&V)||(a.V&U)){
                // An incomplete last word can still improve the best prefix.
                if(a.length<=best)continue;
                int t=anchor+1;
                for(;t<a.length;t++){
                    int x=((q[t]-q[anchor]-a.speed*(t-anchor))%n+n)%n;
                    if((bit(x)&V)||(bit((x+n-a.speed)%n)&U))break;
                }
                if(t>best){
                    fill(path.begin()+anchor,path.begin()+t,a.speed);
                    check(h,t);
                }
                continue;
            }
            if(a.end<0 && a.length<=best)continue;
            fill(path.begin()+anchor,path.begin()+a.length,a.speed);
            check(h,a.length);
            if(a.end>=0 && a.length<m)join(a.end,U|a.U,V|a.V,h);
            if(best==m)return;
        }
    }
    Mask relative(Mask T,int x)const{return (T>>x)|((T&(bit(x)-1))<<(n-x));}
    int longest(const Panel &deck,const Panel &msg){
        B=deck;w=msg;n=B.size();m=w.size();
        path.assign(m,1);q.resize(m);
        Panel ip(n);
        for(int i=0;i<n;i++)ip[B[i]]=i;
        for(int i=0;i<m;i++)q[i]=ip[w[i]];
        best=0;
        arcs.assign(m,{});
        for(int s=0;s<m;s++)for(int d=1;d<n;d++){
            probes++;
            Move a{-1,d,s+1,protect?Mask(1):0,protect?bit(n-d):0};
            for(int t=s+1;t<m;t++){
                int x=((q[t]-q[s]-d*(t-s))%n+n)%n;
                if(!x){
                    if(t>s+1){a.end=t;a.length=t+1;}
                    break;
                }
                Mask u=bit(x),v=bit((x+n-d)%n);
                if((u&a.V)||(v&a.U))break;
                a.U|=u;a.V|=v;a.length=t+1;
            }
            arcs[s].push_back(a);
        }
        check(q[0],1);join(0,protect?1:0,0,q[0]);
        for(int d=1;d<n && best<m;d++){
            Mask U=0,V=0;
            for(int i=0;i<m && best<m;i++){
                probes++;
                int r=((q[i]-i*d)%n+n)%n;
                path[i]=d;
                if(i && !(U&bit(r)) && (!protect || !(V&bit(r)))){
                    check(r,i+1);
                    if(i+1<m)join(i,relative(U,r)|(protect?1:0),relative(V,r),r);
                    path[i]=d;
                }
                U|=bit(r);V|=bit((r+n-d)%n);
                if(U&V)break;
                Mask spare=(bit(n)-1)&~(U|(protect?V:0));
                if(!spare)break;
                if(i+1>best)check(first(spare),i+1);
            }
        }
        return best;
    }
};
struct Backward:Budget{
    Panel q;
    int n,m;
    // At right anchor h, traverse to the left with original speed d. For
    // ordinary r mark r-d. The next h to the left allows a new speed.
    bool extend(int t,int u,int h,Mask letters,Mask occupied){
        tick();
        for(int d=1;d<n;d++){
            probes++;
            Mask used=letters,land=occupied;
            int angle=u;
            for(int i=t;i>=0;i--){
                if(t<m-1 || i<t)angle=(angle+n-d)%n;
                int r=(q[i]+n-angle)%n;
                if(r==h){
                    if(i==t && t<m-1)break;
                    if(protect && i<m-1){
                        land|=bit((r+n-d)%n);
                        if(land&used)break;
                    }
                    if(!i || extend(i-1,angle,h,used,land))return true;
                    if(i==m-1)return false;
                    break;
                }
                used|=bit(r);
                land|=bit((r+n-d)%n);
                if(used&land)break;
                if(!i)return true;
            }
        }
        return false;
    }
    bool possible(const Panel &deck,const Panel &w){
        n=deck.size();m=w.size();
        q.clear();
        for(int c:w)q.push_back(int(find(deck.begin(),deck.end(),c)-deck.begin()));
        for(int h=0;h<n;h++)if(extend(m-1,0,h,protect?bit(h):0,0))return true;
        return false;
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,k;
    while(cin>>n>>k){
        Panel deck(n);
        for(int &x:deck)cin>>x;
        Prefix a;Backward b;
        Packet msgs(k),answers(k);
        Panel start(k,0);
        for(auto &p:msgs){
            int m;cin>>m;p.resize(m);
            for(int &x:p)cin>>x;
        }
        bool left=true;
        while(left){
            left=false;
            for(int i=0;i<k;i++){
                int &u=start[i];
                auto &p=msgs[i];
                if(u>=int(p.size()))continue;
                try{
                    int L=a.longest(deck,Panel(p.begin()+u,p.end()));
                    bool end=(u+L==int(p.size()));
                    assert(b.possible(deck,Panel(p.begin()+u,p.begin()+u+L)));
                    if(!end)assert(!b.possible(deck,Panel(p.begin()+u,p.begin()+u+L+1)));
                    answers[i].push_back(end?-L:L+1);
                    u+=L+1;
                    left|=u<int(p.size());
                }catch(Cap&){
                    answers[i].push_back(0);u=p.size();
                }
            }
        }
        cout<<"[";
        for(auto &a:answers){
            cout<<"[";
            for(int i=0;i<int(a.size());i++)cout<<(i?",":"")<<a[i];
            cout<<"],";
        }
        cout<<"["<<a.nodes<<","<<a.probes<<","<<b.nodes<<","<<b.probes<<"]]\n";
    }
}
