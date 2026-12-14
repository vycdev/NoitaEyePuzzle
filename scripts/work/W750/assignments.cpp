// Second minimum-cost certificate by direct grouped assignment enumeration.
// No prior boundary sets, no use of the mask-cost DP.
#include <cstdio>
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <vector>
#include <ctime>
using I=int64_t;
using Bits=unsigned __int128;
constexpr I p=2147483647;
constexpr int limit=4096,horizon=38*limit+83,inf=1000000;
constexpr Bits bit(int j){return Bits(1)<<j;}
int pop(Bits v){return __builtin_popcountll(v)+__builtin_popcountll(v>>64);}
struct Choice {int lo,hi,nom;};
Choice seq[horizon];
I leaves=0;
struct Group {
    Bits fixed=0,all=0;
    int flexible[83]{},lower[83]{},keys[83]{},len=0,base=0;
    int best;
    bool add(Choice c,int terminal){
        auto [a,b,v]=c;
        if(a==terminal && b==terminal)return false;
        if(a==terminal)a=b;
        if(b==terminal)b=a;
        if(a!=b){
            if(!flexible[a]++)keys[len++]=a;
            lower[a]+=v==a;
        }else{
            fixed|=bit(a);
            base+=v!=a;
        }
        all|=bit(a)|bit(b);
        return true;
    }
    void visit(int i,Bits cover,int cost,int need,Bits mask){
        if(cost>=best || pop(cover&mask)>need)return;
        if(i==len){
            ++leaves;
            if(pop(cover&mask)==need)best=cost;
            return;
        }
        int j=keys[i],m=flexible[j],l=lower[j];
        // Choose how many draws from this adjacent pair go to the
        // lower label. Cheapest given that count keeps min(w,l) originals.
        for(int w=0;w<=m;w++){
            Bits labels=(w?bit(j):0)|(m-w?bit(j+1):0);
            visit(i+1,cover|labels,cost+std::abs(w-l),need,mask);
        }
    }
};
void prepare(int n,int r,I d,bool forbid){
    I x=234899046;
    for(int i=0;i<horizon;i++){
        I v=(n-r)*x+r*(p/2);
        int y=v/p;
        I rem=v%p;
        bool allow=!(forbid && i==180);
        seq[i]={y-(allow && y>0 && rem<d),y+(allow && y<n-1 && rem>=p-d),y};
        x=(x+p*((16807-x%16807)*5790%16807))/16807;
    }
}
int check(int k,int pol,int f,int g,int& depth){
    std::vector<int> costs(g+1,inf);
    costs[g]=0;
    for(int j=k-1;j>=0;j--){
        int h=pol==0?83:pol==1?0:pol==2?82:pol==3?j:82-j;
        int need=81-f;
        Bits mask=~bit(h);
        std::vector<int> more;
        for(int e=g;e<int(costs.size());e++)if(costs[e]<inf){
            for(int t=seq[e].lo;t<=seq[e].hi;t++)if(t!=h){
                Group w;
                w.base=t!=seq[e].nom;
                for(int d=e+1;;d++){
                    assert(d<=e+limit);
                    if(pop(w.fixed&mask)>need)break;
                    if(pop(w.all&mask)>=need){
                        w.best=inf;
                        w.visit(0,w.fixed,w.base,need,mask);
                        if(w.best<inf){
                            if(d>=int(more.size()))more.resize(d+1,inf);
                            more[d]=std::min(more[d],costs[e]+w.best);
                        }
                    }
                    if(!w.add(seq[d],t))break;
                }
            }
        }
        if(more.empty())return -1;
        costs.swap(more);
        ++depth;
    }
    return *std::min_element(costs.begin(),costs.end());
}
int main(){
    clock_t start=clock();
    for(bool forbid:{false,true}){
        for(int n:{82,83})for(int r:{1,0}){
            prepare(n,r,18566772,forbid);
            for(int ai=0;ai<3;ai++){
                int a=ai==0?27:ai==1?30:37;
                for(int k:{a,a+1})for(int pol=(n==82?0:1);pol<=(n==82?0:4);pol++)
                    for(int f:{0,1})for(int c=0;c<4;c++){
                        int id=((((ai*2+k-a)*5+pol)*2+1-r)*2+f)*4+c;
                        int g=(c<2?a:82)-1+c%2,depth=0;
                        int val=check(k,pol,f,g,depth);
                        if(forbid)assert(val<0);
                        printf("%d %d %d %d\n",forbid,id,depth,val);
                        assert(clock()-start<1500.0*CLOCKS_PER_SEC);
                    }
            }
        }
    }
    printf("stats %lld %.6f\n",(long long)leaves,double(clock()-start)/CLOCKS_PER_SEC);
}
