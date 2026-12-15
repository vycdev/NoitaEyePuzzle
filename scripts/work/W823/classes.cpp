#define W823_LIB
#include "wide.cpp"
using Domain=__uint128_t;
inline int count(Domain v){return __builtin_popcountll(v)+__builtin_popcountll(v>>64);}
inline int least(Domain v){
    return Bits(v)?__builtin_ctzll(v):64+__builtin_ctzll(v>>64);
}
struct Available{
    Bits a[4]{};
    void add(int v){a[v>>6]|=bit(v&63);}
    bool any(int i,int j)const{
        int u=i>>6,r=j>>6;
        if(u==r)return a[u]&(~Bits(0)<<(i&63))&through(j&63);
        if((a[u]&(~Bits(0)<<(i&63)))||(a[r]&through(j&63)))return true;
        for(int p=u+1;p<r;p++)if(a[p])return true;
        return false;
    }
};
struct Holds {
    const Index &z;
    Timer timer;
    bool reverse;
    I nodes=0,steps=0;
    Domain allowed[64][64]{},options[30]{};
    Bits group[30]{};
    int order[30],groups,choice[30];
    const U *w;
    Holds(const Index &z,bool alt,Timer t):z(z),timer(t),reverse(alt){
        for(int i=0;i<z.n;i++)for(int j=i+1;j<z.n;j++){
            if(!alt){
                for(int v=0;v<82;v++){
                    bool feasible=false;
                    for(int a:z.at[i][v])for(int b:z.at[j][v])
                        if(a<=b && b-a<=4*(j-i))feasible=true;
                    if(feasible)allowed[i][j]|=Domain(1)<<v;
                }
            }else{
                int prev[82];fill(prev,prev+82,-1000);
                for(int b=0;b<=4*j;b++){
                    if(b<=4*i)prev[z.x[i][b]]=prev[z.second[i][b]]=b;
                    for(int x:{z.x[j][b],z.second[j][b]})
                        if(prev[x]>=b-4*(j-i))allowed[i][j]|=Domain(1)<<x;
                }
            }
        }
    }
    bool forward(Bits work){
        Available cur;
        cur.add(0);
        int prev=0;
        while(work){
            int t=__builtin_ctzll(work);work&=work-1;
            int d=(t-prev)*4;
            const auto &list=z.at[t][choice[w[t]]];
            Available next;
            bool found=false;
            for(int j:list)if(cur.any(max(0,j-d),j)){
                next.add(j);found=true;
            }
            if(!found)return false;
            cur=next;prev=t;
        }
        return true;
    }
    bool backward(Bits work){
        int v[2][256],n=0,p=0,prev=-1;
        while(work){
            int t=63-__builtin_clzll(work);
            work^=bit(t);
            const auto &list=z.at[t][choice[w[t]]];
            int j=0,m=0;
            for(int a:list){
                while(j<n&&v[p][j]<a)j++;
                if(prev<0 || (j<n && v[p][j]<=a+4*(prev-t)))v[1-p][m++]=a;
            }
            if(!m)return false;
            n=m;p=1-p;prev=t;
        }
        return true;
    }
    // One concrete count sequence for a surviving set of classes.
    bool check(Bits mask){
        int parent[64][256],count[64];
        bool active[257]={true};
        for(int t=0;t<z.n;t++){
            bool next[257]={};
            for(int a=0;a<=4*t;a++){
                if((mask&bit(t)) && z.x[t][a]!=choice[w[t]] && z.second[t][a]!=choice[w[t]])continue;
                for(int j=max(0,a-4);j<=a;j++)if(active[j]){
                    parent[t][a]=j;next[a]=true;break;
                }
            }
            memcpy(active,next,sizeof(active));
        }
        int a=find(active,active+257,true)-active;
        assert(a<257);
        for(int t=z.n-1;t>=0;t--){count[t]=a;a=parent[t][a];}
        z.verify(w,count);
        return true;
    }
    bool solve(int depth,Bits used){
        if((++nodes&1048575)==0)timer.check();
        if(depth==groups)return check(used);
        int c=order[depth];
        used|=group[c];
        for(Domain v=options[c];v;v&=v-1){
            choice[c]=least(v);++steps;
            if((reverse?backward(used):forward(used)) && solve(depth+1,used))return true;
        }
        return false;
    }
    bool run(const U *word){
        w=word;groups=0;
        fill(group,group+30,0);
        for(int t=0;t<z.n;t++)if(!z.free_rank[t])group[w[t]]|=bit(t);
        int priority[30];
        for(int c=0;c<30;c++){
            Bits occ=group[c];
            if(!(occ&(occ-1)))continue;
            Domain valid=~Domain(0);
            for(Bits work=occ;work;work&=work-1){
                int j=__builtin_ctzll(work);
                for(Bits u=work&(work-1);u;u&=u-1)valid&=allowed[j][__builtin_ctzll(u)];
                if(!valid)return false;
            }
            options[c]=valid;
            priority[c]=count(valid)*64-__builtin_popcountll(occ);
            order[groups++]=c;
        }
        sort(order,order+groups,[&](int a,int b){
            if(priority[a]!=priority[b])return priority[a]<priority[b];
            return reverse?a>b:a<b;
        });
        return solve(0,0);
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==3);
    bool alt=string(argv[1])=="B";
    Timer tm{alt?249.:179.};
    ofstream log(argv[2],ios::binary);
    map<int,Stream> streams;
    int size,num,ncells,n;
    while(cin>>size>>num>>ncells>>n){
        Text book(size);vector<int> idx(num);
        for(auto &v:book){int t;cin>>t;v=t;}
        for(auto &i:idx){cin>>i;assert(i+n<=size);}
        while(ncells--){
            string tag;int stop,dir,k;
            cin>>tag>>stop>>dir>>k;
            Text y(n);
            for(auto &v:y){int t;cin>>t;v=t;}
            assert(cin && k==4 && dir==2);
            streams.try_emplace(stop,alt,stop,73);
            Index z(k,streams.at(stop),dir,y,alt,stop);
            Holds r(z,alt,tm);
            int ok=0;
            for(int i:idx){
                bool pass=r.run(book.data()+i);
                ok+=pass;log.put(pass);
            }
            cout<<tag<<' '<<idx.size()<<' '<<ok<<' '<<r.nodes<<' '<<r.steps<<' '<<seconds()<<endl;
            tm.check();
        }
    }
    assert(cin.eof()&&log);
}
