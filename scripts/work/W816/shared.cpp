// Signed sums mod m. Each proof consists of variable numbers in preorder,
// or -1 at an empty domain. No branch values or propagations are trusted.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <map>
#include <vector>
using namespace std;
using Mask=uint32_t;
constexpr int N=83;
using State=array<Mask,N>;
struct Input{int g,h;Mask set;};
using Pair=pair<int,int>;
inline int low(Mask x){return __builtin_ctz(x);}
inline int width(Mask x){return __builtin_popcount(x);}
inline double cpu(){return double(clock())/CLOCKS_PER_SEC;}
struct Cap{};
struct Budget{
    long long count=0;
    double end;
    void tick(){if(((++count)&511)==1 && cpu()>=end) throw Cap{};}
};
struct Search{
    int m,n,e,d,anchor=0;
    Mask full;
    struct Arc{int to;Mask base;};
    vector<Arc> out[N];
    int weight[N]{};
    Budget budget;
    vector<int8_t> proof;
    State initial,answer;
    Mask roll(Mask x,int r)const{return ((x<<r)|(x>>(m-r)))&full;}
    Mask reflect(Mask x)const{
        if(e==1)return x;
        Mask b=0;
        for(;x;x&=x-1)b|=1u<<((m-low(x))%m);
        return b;
    }
    void setup(const vector<Input>& data){
        full=(1u<<m)-1;
        initial.fill(full);
        map<Pair,Mask> pairs;
        for(auto [g,h,S]:data){
            Mask residual=roll(S,(m-d)%m);
            if(g==h){
                for(int v=0;v<m;v++)if(!(residual&(1u<<((v+e*v)%m))))
                    initial[g]&=~(1u<<v);
                continue;
            }
            if(g>h){swap(g,h);residual=reflect(residual);}
            auto i=pairs.emplace(Pair{g,h},full).first;
            i->second&=residual;
        }
        for(auto [uv,R]:pairs){
            auto [u,v]=uv;
            out[u].push_back({v,reflect(R)});
            out[v].push_back({u,R});
            weight[u]+=1000/(1+width(R));
            weight[v]+=1000/(1+width(R));
        }
        int best=-1;
        for(int i=0;i<n;i++){
            int score=0;
            for(auto a:out[i])score+=(weight[i]+weight[a.to])/(1+width(a.base));
            if(score>best){best=score;anchor=i;}
            sort(out[i].begin(),out[i].end(),[](Arc a,Arc b){return width(a.base)<width(b.base);});
        }
        if(e<0)initial[anchor]&=1;
        else if(m%2==0)initial[anchor]&=(1u<<(m/2))-1;
    }
    bool dead(){proof.push_back(-1);return false;}
    bool solve(State s,int start=-1){
        budget.tick();
        if(proof.size()>90000000)throw Cap{};
        int stack[N],len=0;
        bool waiting[N]{};
        auto put=[&](int i){if(!waiting[i]){stack[len++]=i;waiting[i]=true;}};
        if(start<0){
            for(int i=0;i<n;i++){if(!s[i])return dead();put(i);}
        }else put(start);
        while(len){
            int i=stack[--len];waiting[i]=false;
            int w=width(s[i]);
            for(auto a:out[i]){
                if(w+width(a.base)>m)continue;
                Mask possible=0,old=s[a.to];
                for(Mask b=s[i];b;b&=b-1){
                    int r=low(b);
                    possible|=roll(a.base,e<0?r:m-r);
                    if(!(old&~possible))break;
                }
                Mask keep=old&possible;
                if(!keep)return dead();
                if(keep!=old){s[a.to]=keep;put(a.to);}
            }
        }
        int best=-1,k=m+1,score=-1;
        for(int i=0;i<n;i++){
            int w=width(s[i]);
            if(out[i].empty()||w<2||w>k)continue;
            int priority=weight[i];
            for(auto a:out[i])if(width(s[a.to])>1)priority+=1500/width(s[a.to]);
            if(w<k||priority>score){best=i;k=w;score=priority;}
        }
        if(best<0){answer=s;return true;}
        proof.push_back(best);
        for(Mask b=s[best];b;b&=b-1){
            s[best]=b&-b;
            if(solve(s,best))return true;
        }
        return false;
    }
};
// Rebuild the relations from the second input as explicit tables of allowed
// pairs. Intersect in both directions. Use a queue and test recipient values.
struct Checker{
    using Table=array<Mask,30>;
    struct Rule{int j;Table support;};
    vector<Rule> out[N];
    State start;
    int m,n;
    Budget budget;
    size_t cursor=0;
    const vector<int8_t>& proof;
    explicit Checker(const vector<int8_t>& p):proof(p){}
    void setup(const vector<Input>& data,int e,int d,int anchor){
        assert(0<=anchor&&anchor<n);
        Mask all=(1u<<m)-1;
        start.fill(all);
        map<Pair,Table> pairs;
        Table base;base.fill(all);
        for(auto [g,h,S]:data){
            if(g==h){
                Mask keep=0;
                for(int x=0;x<m;x++)if((S>>(((1+e)*x+d)%m))&1)keep|=1u<<x;
                start[g]&=keep;
                continue;
            }
            auto &a=pairs.emplace(Pair{g,h},base).first->second;
            auto &b=pairs.emplace(Pair{h,g},base).first->second;
            for(int x=0;x<m;x++)for(int y=0;y<m;y++)
                if(!((S>>((x+e*y+d+m)%m))&1)){
                    a[y]&=~(1u<<x);
                    b[x]&=~(1u<<y);
                }
        }
        for(auto &kv:pairs)out[kv.first.first].push_back({kv.first.second,kv.second});
        // Keep the least residue in each orbit of translations preserving all sums.
        for(int x=0;x<m;x++)for(int t=1;t<m;t++)
            if(((1+e)*t)%m==0 && (x+t)%m<x)start[anchor]&=~(1u<<x);
    }
    void read(State s,int split=-1){
        budget.tick();
        assert(cursor<proof.size());
        int branch=proof[cursor++];
        int q[N],front=0,back=0;
        bool pending[N]{};
        auto put=[&](int i){if(!pending[i]){pending[i]=true;q[(back++)%N]=i;}};
        if(split<0){
            for(int i=0;i<n;i++){if(!s[i]){assert(branch==-1);return;}put(i);}
        }else put(split);
        while(front<back){
            int i=q[(front++)%N];pending[i]=false;
            for(const auto& rule:out[i]){
                int j=rule.j;
                Mask old=s[j];
                for(Mask b=old;b;b&=b-1)if(!(s[i]&rule.support[low(b)]))s[j]&=~(b&-b);
                if(!s[j]){assert(branch==-1);return;}
                if(old!=s[j])put(j);
            }
        }
        assert(branch>=0&&branch<n&&width(s[branch])>=2);
        Mask remaining=s[branch];
        for(int v=0;v<m;v++)if((remaining>>v)&1){
            s[branch]=1u<<v;
            read(s,branch);
        }
    }
};
int main(){
    int n,m,q,e,d;
    double a,b;
    while(scanf("%d%d%d%d%d%lf%lf",&n,&m,&q,&e,&d,&a,&b)==7){
        assert(n>0&&n<=N&&m>=2&&m<=30&&e*e==1&&d>=0&&d<m);
        vector<Input> first(q),physical(q);
        for(auto rows:{&first,&physical})for(auto& x:*rows){
            int ok=scanf("%d%d%u",&x.g,&x.h,&x.set);
            assert(ok==3&&x.g>=0&&x.h>=0&&x.g<n&&x.h<n&&!(x.set>>m));
        }
        double t=cpu(),mid=t;
        Search s{};s.n=n;s.m=m;s.e=e;s.d=d;s.budget.end=t+a;
        Checker check(s.proof);check.n=n;check.m=m;
        int result=-1;
        try{
            s.setup(first);
            bool sat=s.solve(s.initial);
            mid=cpu();
            if(mid>t+a)throw Cap{};
            check.budget.end=mid+b;
            if(!sat){
                check.setup(physical,e,d,s.anchor);
                check.read(check.start);
                assert(check.cursor==s.proof.size());
            }
            if(cpu()<=mid+b)result=sat?1:0;
        }catch(Cap&){if(!check.budget.end)mid=cpu();}
        printf("%d %lld %lld %.7f %.7f %d",result,s.budget.count,check.budget.count,mid-t,cpu()-mid,s.anchor);
        if(result==1)for(int i=0;i<n;i++)printf(" %d",low(s.answer[i]));
        puts("");fflush(stdout);
    }
}
