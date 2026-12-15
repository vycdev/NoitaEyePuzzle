// Arbitrary constants by panel. Two traversals use opposite normalization,
// different panel orders and separately constructed support relations.
#define SUBROUTINE
#define CACHE
#include "scan.cpp"
using Big=uint64_t;
struct Constraints{
    int m,n;
    U full;
    bool ok=true;
    vector<array<U,9>> rows;
    void insert(const array<U,9>& row){
        int count=0;
        for(int p=0;p<n;p++){
            if(!row[p])ok=false;
            if(row[p]!=full)count++;
        }
        if(count>1)rows.push_back(row);
    }
    void input(Cell& c,const List& cols,bool rev){
        m=c.m;n=int(c.wires.size());full=c.full;
        U start=(1u<<(m+1))-1;
        if(!rev){
            Cell::RowSet x,y;
            c.tables(cols,x,y);
            for(int v:c.reset)start&=x[v];
            for(auto& group:c.groups){
                array<U,9> row;row.fill(full);
                for(auto o:group){
                    int j=c.tape[o.t];U v=x[o.y]&full;
                    row[o.p]&=(v>>j)|(v<<(m-j));
                }
                insert(row);
            }
        }else{
            // From actual glyphs. For each panel test all possible sums
            // by deleting the predecessor and emitting forward.
            map<pair<int,int>,array<U,9>> groups;
            array<U,9> all;all.fill(full);
            for(int p=n-1;p>=0;p--){
                auto& w=c.wires[p];
                int initial=c.f==1?c.deck[0]:w[2];
                for(int l=int(w.size())-1;l>=c.f;l--){
#ifdef OPEN_PAIR
                    if(l<c.f+2)continue;
#endif
                    int g=l==c.f?initial:w[l-1];
                    int h=l<=c.f+1?initial:w[l-2];
                    int t=l-c.f;
                    U allow=0;
                    for(int x=0;x<m+!t;x++){
                        int r=t?(x+c.tape[t])%m:x;
                        for(int j:cols)if(c.physical[g][c.Q[r][j]]==w[l]){
                            allow|=1u<<x;break;
                        }
                    }
                    if(!t)start&=allow;
                    else groups.emplace(pair<int,int>{g,h},all).first->second[p]&=allow;
                }
            }
            for(auto& entry:groups)insert(entry.second);
        }
        if(!start||c.forbidden)ok=false;
    }
};
using Bias=array<int,9>;
struct Result{
    Big counts[10]{},sum[10]{};
    Big steps=0;
    bool complete=false;
    void add(const Bias& norm,int n,int distinct){
        Big code=1;
        for(int i=1;i<n;i++)code=code*31+norm[i];
        counts[distinct]++;
        sum[distinct]+=code*(code+0xe9745d3b3ULL);
    }
};
struct Menu{
    int m,n,mode,maxdistinct;
    U full;
    struct Test{int p;U possible[30]{};};
    struct Multi{vector<Test> users;};
    vector<Multi> tests[9];
    U compatible[9][9][30]{};
    Bias order{},assigned{},norm{};
    Result result;
    double deadline;
    void setup(const Constraints& c,int rev){
        mode=rev;m=c.m;n=c.n;full=c.full;
        for(int i=0;i<n;i++)for(int j=0;j<n;j++)
            for(int b=0;b<m;b++)compatible[i][j][b]=full;
        for(auto& row:c.rows){
            for(int p=0;p<n;p++)if(row[p]!=full)for(int q=0;q<n;q++)if(q!=p&&row[q]!=full){
                if(!mode){
                    U rel=0;
                    for(U k=row[p];k;k&=k-1){
                        int x=low(k);
                        rel|=(row[q]>>x)|(row[q]<<(m-x));
                    }
                    rel&=full;
                    for(int x=0;x<m;x++)compatible[p][q][x]&=(rel<<x)|(rel>>(m-x));
                }else{
                    // Direct support by enumerating the two offsets.
                    for(int d=0;d<m;d++){
                        bool yes=false;
                        for(int r=0;r<m;r++)if((row[p]>>r&1)&&(row[q]>>((r+d)%m)&1)){yes=true;break;}
                        if(!yes)for(int x=0;x<m;x++)compatible[p][q][x]&=~(1u<<((x+d)%m));
                    }
                }
            }
        }
        U used=0;
        for(int l=0;l<n;l++){
            int best=-1;double score=-1;
            for(int t=0;t<n;t++){
                int p=mode?n-1-t:t;
                if((used>>p)&1)continue;
                double w=0;
                for(int q=0;q<n;q++)if((used>>q)&1)
                    w+=(m-size_of(compatible[q][p][0]))*50;
                for(auto& g:c.rows)if(g[p]!=full){
                    int degree=0;
                    for(U rest=used;rest;rest&=rest-1)degree+=(g[low(rest)]!=full);
                    if(degree>=2)w+=mode?30:80;
                }
                if(w>score){best=p;score=w;}
            }
            order[l]=best;used|=1u<<best;
            for(auto& g:c.rows)if(g[best]!=full){
                Multi rule;
                for(int j=l;j>=0;j--){
                    int p=order[j];
                    if(g[p]==full)continue;
                    Test term;term.p=p;
                    for(int d=0;d<m;d++){
                        if(!mode)term.possible[d]=((g[p]>>d)|(g[p]<<(m-d)))&full;
                        else for(int r=0;r<m;r++)if(g[p]>>((r+d)%m)&1)term.possible[d]|=1u<<r;
                    }
                    rule.users.push_back(term);
                }
                // All pairs were checked above. For larger sets, check
                // common support even on partial assignments.
                if(rule.users.size()>2)tests[l].push_back(rule);
            }
        }
    }
    template<typename Action> void visit(int l,U distinct,Action& action){
        if(((++result.steps)&8191)==0 && now()>deadline)throw Cap{};
        int p=order[l];
        U values=l?full:1;
        if(size_of(distinct)==maxdistinct)values&=distinct;
        for(int j=l-1;j>=0&&values;j--){
            int q=order[j];
            values&=compatible[q][p][assigned[q]];
        }
        for(;values;values&=values-1){
            int d=low(values);
            assigned[p]=d;
            bool ok=true;
            for(auto& rule:tests[l]){
                U possible=full;
                for(auto& a:rule.users)possible&=a.possible[assigned[a.p]];
                if(!possible){ok=false;break;}
            }
            if(!ok)continue;
            U all=distinct|(1u<<d);
            if(l+1<n)visit(l+1,all,action);
            else{
                for(int i=0;i<n;i++)norm[i]=(assigned[i]-assigned[0]+m)%m;
                int width=size_of(all);
                result.add(norm,n,width);
                action(norm,width);
            }
        }
    }
    template<typename Action> void run(const Constraints& c,int rev,int k,double limit,Action action){
        deadline=now()+limit;maxdistinct=k;
        try{
            if(c.ok){setup(c,rev);visit(0,0,action);}
            result.complete=now()<=deadline;
        }catch(Cap&){}
    }
};
void show(const Result& r,int k,double time){
    printf("%d %.7f %llu",int(r.complete),time,(unsigned long long)r.steps);
    for(int i=1;i<=k;i++)printf(" %llu %llu",(unsigned long long)r.counts[i],(unsigned long long)r.sum[i]);
    puts("");
}
#ifndef BIAS_RUN
int main(){
    int mode,m,f,k;
    double cap;
    while(scanf("%d%d%d%d%lf",&mode,&m,&f,&k,&cap)==5){
        Constraints a{},b{};
        Cell c;
        List cols;
        if(mode==0){
            int count;int ok=scanf("%d",&count);assert(ok==1);
            a.m=m;a.n=f;a.full=(1u<<m)-1;
            while(count--){
                array<U,9> row{};
                for(int p=0;p<f;p++){ok=scanf("%u",&row[p]);assert(ok==1);}
                a.insert(row);
            }
            b=a;
        }else{
            cols.resize(m);
            for(int& x:cols){int ok=scanf("%d",&x);assert(ok==1);}
            c.read(m,f);a.input(c,cols,false);b.input(c,cols,true);
            assert(a.ok==b.ok);
            auto first=a.rows,second=b.rows;
            sort(first.begin(),first.end());sort(second.begin(),second.end());assert(first==second);
        }
        Menu A,B;
        double t=now();
        auto noop=[](const Bias&,int){};
        A.run(a,0,k,cap,noop);
        double mid=now();
        B.run(b,1,k,cap,noop);
        double end=now();
        if(A.result.complete&&B.result.complete)for(int i=1;i<=k;i++){
            assert(A.result.counts[i]==B.result.counts[i]);
            assert(A.result.sum[i]==B.result.sum[i]);
        }
        show(A.result,k,mid-t);show(B.result,k,end-mid);
        fflush(stdout);
    }
}
#endif
