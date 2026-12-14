// Second exact solver, independent of lattice.h and basis.py.
// Write the FIRST sampled state as (b << 18) + j. Preindex the three
// low-part contributions for all j. They add modulo p, not modulo 2^31.
#include <cstdint>
#include <cassert>
#include <iostream>
#include <algorithm>
#include <array>
#include <random>
#include <numeric>
using namespace std;
using Long=int64_t;
constexpr Long P=2147483647;
constexpr int M=1<<18;
constexpr int N=11;
using Sequence=array<int,N>;
using Wide=array<Long,N>;
int head[M],linkTo[M];
Wide weight;
Long groups[7],blocks[7],probes[7];

int bucket(int x,int y,int z){return ((x*64)+y)*64+z;}
int coarse(Long s){return s>>25;}
void prepare(){
    assert(weight[0]==1);
    fill_n(head,M,-1);
    for(Long j=0;j<M;j++){
        int id=bucket(coarse(j*weight[1]%P),coarse(j*weight[2]%P),coarse(j*weight[3]%P));
        linkTo[j]=head[id];head[id]=j;
    }
}
Long sub(Long a,Long b){return a<b?a-b+P:a-b;}

Long ceil_div(Long x,Long y){return (x+y-1)/y;}
Long cut(int v,int n,int law){
    if(v<=0)return 1;
    if(v>=n)return P;
    if(law==0)return ceil_div(v*P,n);
    if(law==1)return ceil_div((2*v-1)*P,2*(n-1));
    Long q=Long(v/(n*4.656612875e-10));
    auto sample=[&](Long s){return int((s*4.656612875e-10)*n);};
    while(sample(q)<v)++q;
    while(sample(q-1)>=v)--q;
    return q;
}
struct Query{
    int len,n,law,deal;
    Sequence v;
    Wide low,high;
    bool ranges(){
        assert(n>=39 && n<=256 && len>=9 && len<=11);
        int pack[256];
        if(deal)iota(pack,pack+n,0);
        for(int i=0;i<len;i++){
            int width=n-(deal?i:0);
            int digit=v[i];
            if(deal){
                digit=find(pack,pack+width,v[len-1-i])-pack;
                if(digit==width)return false;
                swap(pack[digit],pack[width-1]);
            }
            if(digit<0||digit>=width)return false;
            low[i]=cut(digit,width,law);
            high[i]=cut(digit+1,width,law)-1;
        }
        return true;
    }
    template<class Emit>void solve(int family,Emit emit){
        if(!ranges())return;
        groups[family]++;
        for(Long big=low[0]/M*M;big<=high[0];big+=M){
            blocks[family]++;
            int start[4],stop[4];
            for(int i=1;i<=3;i++){
                Long amount=big*weight[i]%P;
                Long lo=sub(low[i],amount),hi=sub(high[i],amount);
                start[i]=coarse(lo);
                stop[i]=coarse(hi)+(hi<lo?64:0);
            }
            for(int i=start[1];i<=stop[1];i++)
            for(int j=start[2];j<=stop[2];j++)
            for(int k=start[3];k<=stop[3];k++){
                int cell=bucket(i&63,j&63,k&63);
                for(int u=head[cell];u!=-1;u=linkTo[u]){
                    probes[family]++;
                    Long x=big+u;
                    bool good=true;
                    for(int t=0;t<len;t++){
                        Long s=t?x*weight[t]%P:x;
                        if(s<low[t]||s>high[t]){good=false;break;}
                    }
                    if(good)emit(x*1407677000%P);
                }
            }
        }
    }
};
int controls(bool ordinary){
    int cases=0;
    for(Long x:{1L,2L,262143L,262144L,262145L,2147483646L,2147483645L,1836275323L}){
        for(int law=0;law<3;law++)for(int n:{39,83,256})for(int d=0;d<=ordinary;d++){
            Query q{};
            q.n=n;q.len=9;q.law=law;q.deal=d;
            int deck[256];iota(deck,deck+n,0);
            for(int t=0;t<9;t++){
                Long s=x*weight[t]%P;
                int width=n-t*d;
                int y=law==0?(width*s)/P:law==1?((width-1)*s+P/2)/P:int((s*4.656612875e-10)*width);
                if(d)swap(deck[width-1],deck[y]);
                else q.v[t]=y;
            }
            if(d)copy(deck+n-9,deck+n,q.v.begin());
            int ok=0;
            q.solve(0,[&](Long z){ok+=z*16807%P==x;});
            assert(ok==1);
            cases++;
        }
    }
    return cases;
}

int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int family,id;
    int plants=0;
    while(cin>>family>>id){
        if(!family){
            for(auto& x:weight)cin>>x;
            prepare();plants+=controls(id==0);
            continue;
        }
        Query q{};
        cin>>q.n>>q.law>>q.deal>>q.len;
        for(int j=0;j<q.len;j++)cin>>q.v[j];
        auto run=[&](int pos,int y){
            q.solve(family,[&](Long z){cout<<"hit "<<family<<" "<<id<<" "<<pos<<" "<<y<<" "<<z<<"\n";});
        };
        if(family==4){
            for(int j=0;j<9;j++){
                int prev=q.v[j];
                for(int y=0;y<83;y++)if(y!=prev){
                    q.v[j]=y;run(j,y);
                }
                q.v[j]=prev;
            }
        }else run(-1,-1);
    }
    cout<<"controls "<<plants<<"\n";
    for(int i=1;i<=6;i++)cout<<"checked "<<i<<" "<<groups[i]<<" "<<blocks[i]<<" "<<probes[i]<<"\n";
}
