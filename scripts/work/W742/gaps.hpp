// Alternate test. Put one required spelling at the origin. Each forced
// spelling has an unknown ordinal; every turn start has determined count
// relative to that ordinal. Successive points must fit their cyclic gaps.
// Raise ordinals from their lower bounds until consistent or too large.
// No call to the compressed prefix solver, even for one occurrence.
struct Pin {int at,j; bool turn;};
U gaps(const Row *r,int h,U own,U free,int n,int maxm,const Byte *q,bool minimal){
    int base=r[0].b;
    int forced[N+1]={},room[N+1]={};
    for(int u=0;u<n;u++){
        U z=bit((base+u)%n);
        forced[u+1]=forced[u]+bool(z&own);
        room[u+1]=room[u]+bool(z&(free|own));
    }
    int l=forced[n],hi=min(maxm,room[n]);
    if(l>hi)return 0;
    int a[T],b[T],low[T],high[T]; Pin pins[2*T+1];
    for(int j=0;j<h;++j){
        a[j]=(r[j].a+n-base)%n;b[j]=(r[j].b+n-base)%n;
        pins[2*j]={a[j],j,true}; pins[2*j+1]={b[j],j,false};
        low[j]=forced[b[j]]-forced[a[j]]+(a[j]>b[j]?l:0);
        high[j]=room[b[j]]-room[a[j]]+(a[j]>b[j]?room[n]:0);
    }
    int len=2*h; pins[len]={n,0,false};
    sort(pins,pins+len,[](Pin p,Pin t){return p.at<t.at;});
    U ans=0;
    for(int m=l;m<=hi;m++){
        int id[T],val[T],cap[T];
        bool ok=true;
        for(int j=0;j<h;++j){
            int goal=q[r[j].i*(n+1)+m];
            if(goal<low[j]||goal>high[j]||m-goal<l-low[j]||m-goal>room[n]-high[j]){
                ok=false;break;
            }
            id[j]=forced[b[j]];
            cap[j]=min(room[b[j]],m-l+forced[b[j]]);
            val[j]=(a[j]>b[j]?m:0)-goal;
        }
        if(!ok)continue;
        if(h>1){
            auto total=[&](Pin p){return p.at==n?m:id[p.j]+(p.turn?val[p.j]:0);};
            bool again=true;
            while(ok&&again){
                again=false;
                for(int i=1;i<=len;i++){
                    Pin u=pins[i-1],v=pins[i];
                    int diff=total(v)-total(u);
                    int need=forced[v.at]-forced[u.at],avail=room[v.at]-room[u.at];
                    if(diff>=need && diff<=avail)continue;
                    if(u.j==v.j){ok=false;break;}
                    int j=diff<need?v.j:u.j;
                    id[j]+=(diff<need?need-diff:diff-avail);
                    if(id[j]>cap[j]){ok=false;break;}
                    again=true;
                }
            }
        }
        if(ok){
            ans|=bit(m);
            if(minimal)break;
        }
    }
    return ans;
}

int gap_screen(int n,int A,int len,int reset,const Byte *s,const Byte *k,
        const Byte *y,const Byte *q,Byte &bad,Byte *domains){
    int owner[N]; fill_n(owner,n,-1);
    int prev=0, head[N],link[T],freq[N]={};
    fill_n(head,A,-1);
    Row events[T]; U fixed[N]={},free=bit(n)-1;
    bad=0; int unused=A;
    for(int i=0;i<len;i++){
        if(i==reset)prev=0;
        int a=(prev+k[i])%n, b=(prev+k[i]+y[i])%n;
        int x=s[i];
        if(owner[b]!=-1&&owner[b]!=x){bad=i+1;return 0;}
        owner[b]=x; fixed[x]|=bit(b);free&=~bit(b);
        events[i]={a,b,i};link[i]=head[x];head[x]=i;
        if(!freq[x]++)--unused;
        prev=x;
    }
    bool short_test=unused && !domains;
    bool empty=false;
    int limit=n-A+1,minsum=unused;
    int holes=count1(free);
    bool dp[N+1]={true};
    for(int pass=0;pass<2;pass++)for(int x=0;x<A;x++){
        if((freq[x]>1)!=(pass==0))continue;
        if(short_test&&freq[x]<2){
            // A single event always admits the singleton pool.
            if(freq[x]==1)++minsum;
            continue;
        }
        Row list[T]; int h=0;
        for(int j=head[x];j!=-1;j=link[j])list[h++]=events[j];
        U choices=h?gaps(list,h,fixed[x],free,n,limit,q,short_test):
                    bit(min(holes,limit)+1)-2;
        if(!choices){
            if(!domains)return 1;
            empty=true;continue;
        }
        if(short_test){minsum+=first(choices);continue;}
        bool tmp[N+1]={};
        for(int z=1;z<=limit;z++)if(choices&bit(z)){
            if(domains)domains[x*(n+1)+z]=1;
            for(int i=z;i<=n;i++)tmp[i]|=dp[i-z];
        }
        copy(tmp,tmp+n+1,dp);
    }
    if(empty||(unused&&!holes))return 1;
    // Spare copies can all go to one unused name since m<=n+1-A
    // and no more than 'holes' positions remain.
    return (short_test?minsum<=n:dp[n])?3:2;
}
