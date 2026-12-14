// Two independent cutoff engines on the comparison triangle.
#include "plane.hpp"
struct Rule {
    int a,k,pol,f,g;
    int hold(int j)const{return std::array<int,5>{-1,0,82,j,82-j}[pol];}
};
struct Occ {int t,s;};
int pop(Bits v){return __builtin_popcountll(v)+__builtin_popcountll(v>>64);}
struct Search {
    bool alt;
    L target;
    Poly domain={{0,0,1},{1,0,1},{0,P,1}};
    Line lines[MAX];
    int q[MAX]{},cutoff[MAX]{},span=0;
    std::vector<Occ> occ[83];
    int nodes=0,steps=0,unknown=0,peak=0,n=0,hit=0,high=0;
    Rule answer{};
    Poly witness;
    Search(L x,bool mode):alt(mode),target(x) {
        std::vector<std::pair<Line,bool>> filters;
        for(int i=82;i>=74;--i) {
            x=M*x%P;
            L k=i*x%P;
            filters.push_back({{x,P-k},2*k>P});
        }
        if(mode)std::reverse(filters.begin(),filters.end());
        for(auto f:filters)domain=clip(domain,f.first,f.second);
    }
    void prepare(int bins){
        n=bins;
        for(auto& col:occ) col.clear();
        std::fill_n(cutoff,MAX,0);
        L x=target;
        for(int i=0;i<MAX;i++){
            L y=(n-1)*x;
            lines[i]={x,P-y%P};
            q[i]=y/P;
            if(!alt){
                occ[q[i]].push_back({i,0});
                occ[q[i]+1].push_back({i,1});
                x=x*inv%P;
            }else x=(x+P*(x%M*lift%M))/M;
        }
    }
    int bracket(int e){
        // Two draws bracketing the terminal and separated by <=1/n
        // force one repeat under every point in the triangle.
        if(cutoff[e])return cutoff[e];
        L low=0,hi=P,x=lines[e].x;
        for(int j=e+1;j<=e+CAP && j<MAX;j++){
            L v=lines[j].x;
            if(v==x) return cutoff[e]=j;
            if(v<x) low=std::max(low,v); else hi=std::min(hi,v);
            if(low && hi<P && n*(hi-low)<=P)return cutoff[e]=j;
        }
        throw CellCap();
    }
    bool impossible(int g){
        // Even counting BOTH possible interpretations of every undecided
        // draw, a complete row needs at least 81 different raw labels.
        int stop=bracket(g);
        Bits pool=0;
        int terminal=side(domain,lines[g]);
        for(int i=g;i<stop;i++){
            int b=side(domain,lines[i]);
            if(i>g && b>=0 && terminal>=0 && q[g]+terminal==q[i]+b) break;
            pool|=Bits(b<0?3:1<<b)<<q[i];
        }
        return pop(pool)<81;
    }
    struct Decision {int pos,split;};
    Decision first(const Poly& poly,int e,int end,int hold,int force){
        int early[83],late[83],l=0;
        for(int b=0;b<n;b++) if(b!=hold){
            const auto& col=occ[b];
            auto it=std::lower_bound(col.begin(),col.end(),e,[](auto x,int v){return x.t<v;});
            int u=end,v=end;
            for(;it!=col.end() && it->t<end;++it){
                int bit=side(poly,lines[it->t]);
                if(bit==it->s){v=it->t;break;}
                if(bit<0 && u==end)u=it->t;
            }
            early[l]=std::min(u,v);
            late[l++]=v;
        }
        assert(l==82);
        auto rank=[&](int* z){
            int a=-1,b=-1;
            for(int j=0;j<82;j++){
                b=std::max(b,std::min(a,z[j]));
                a=std::max(a,z[j]);
            }
            return force?b:a;
        };
        int a=rank(early),b=rank(late);
        if(a==b)return {a+1,-1};
        for(int j=0;j<82;j++)if(early[j]<=a && a<late[j])return {-1,early[j]};
        std::abort();
    }
    Decision prefix(const Poly& poly,int e,int end,int hold,int force) {
        Bits mask=hold<0?~Bits(0):~(Bits(1)<<hold);
        Bits sure=0,maybe=0;
        for(int j=e;j<end;j++){
            int bit=side(poly,lines[j]);
            if(bit<0) maybe|=Bits(3)<<q[j];
            else sure|=Bits(1)<<(q[j]+bit);
            if(pop((sure|maybe)&mask)<82-force) continue;
            if(pop(sure&mask)>=82-force) return {j+1,-1};
            for(int t=j;t>=e;t--){
                if((Bits(3)<<q[t])&mask&~sure && side(poly,lines[t])<0)return {-1,t};
            }
            std::abort();
        }
        return {end+1,-1};
    }
    bool walk(const Poly& poly,Rule c,int left,int right,int depth,int recursion=0){
        if(++nodes>2000000)throw Cap();
        if(recursion>500)throw CellCap();
        while(depth<c.k){
            ++steps;
            if(right>=MAX)throw CellCap();
            int h=c.hold(c.k-1-depth);
            // Beyond this bound all candidate terminal draws would be
            // duplicates. Only use it when the two threshold windows need it.
            int end=std::min(MAX,left+CAP);
            if(right>=end)throw CellCap();
            auto cut=[&](int e){
                return alt?prefix(poly,e,end,h,c.f):first(poly,e,end,h,c.f);
            };
            auto a=cut(alt?right:left),b=a;
            if(a.split<0)b=cut(alt?left:right);
            if(b.split>=0){
                Line w=lines[b.split];
                assert(side(poly,w)<0);
                return walk(clip(poly,w,alt),c,left,right,depth,recursion+1) ||
                       walk(clip(poly,w,!alt),c,left,right,depth,recursion+1);
            }
            int u=alt?b.pos:a.pos,v=alt?a.pos:b.pos;
            assert(u<=v);
            if(v>end){
                for(int e=left;e<right;e++) if(bracket(e)>end)throw CellCap();
            }
            if(u==v)return false;
            if(v-1>left+CAP)throw CellCap();
            peak=std::max(peak,v-1-left);
            left=u;right=v;depth++;
        }
        answer=c;witness=poly;hit=left;
        return true;
    }
    bool run(){
        for(int n0:{82,83}){
            int bins=alt?165-n0:n0;
            prepare(bins);
            std::vector<Rule> todo;
            for(int g:{26,27,29,30,36,37,81,82}){
                if(!alt){
                    try {if(impossible(g))continue;}
                    catch(CellCap&){} // no short bracket, keep all rules
                }
                for(int a:{27,30,37})if(g==a-1 || g==a || g>=81)
                    for(int k:{a,a+1})for(int pol=(bins==82?0:1);pol<=(bins==82?0:4);pol++)
                        for(int f:{0,1})todo.push_back({a,k,pol,f,g});
            }
            if(alt)std::reverse(todo.begin(),todo.end());
            for(auto c:todo){
                try {if(walk(domain,c,c.g,c.g+1,0))return true;}
                catch(CellCap&){unknown++;}
            }
        }
        return false;
    }
    void print(){
        printf("%lld %d %d %d %d %d %d %d %d %d %d %d",(long long)target,nodes,steps,unknown,peak,
               answer.a,answer.k,answer.pol,answer.f,answer.g,hit,int(witness.size()));
        for(auto v:witness) printf(" %lld %lld %lld",(long long)v.u,(long long)v.v,(long long)v.d);
        puts("");
    }
};
int main(int argc,char** argv){
    assert(argc==2);
    int x,i=0;
    clock_t start=clock();
    while(scanf("%d",&x)==1){
        Search s(x,atoi(argv[1]));
        try{s.run();}catch(Cap&){s.unknown++;}
        s.print();
        double t=double(clock()-start)/CLOCKS_PER_SEC;
        if(++i%50==0){fprintf(stderr,"%d %.5f\n",i,t);fflush(stdout);}
        if(t>1490)return 2;
    }
    fprintf(stderr,"cpu %.5f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
