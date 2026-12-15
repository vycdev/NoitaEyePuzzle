// Fixed graph, varying incidences. All roots and splits rechecked from
// explicit residue tables built from forward emissions.
#define BIAS_RUN
#include "bias.cpp"
#ifdef QUICK
#include "quick.hpp"
#endif
struct Graph{
#ifdef QUICK
    QuickCheck checker;
    U negative[3][1024]{};
#endif
    struct Incident {int opposite,index;};
    vector<Incident> incident[N];
    vector<U> forward,back;
    vector<int> widths;
    int m,n,order=0;
    int score[N];
    U full;
    vector<uint16_t> proof;
    Domains answer;
    Budget budget{};
    void init(int mod,int count,const vector<Edge>& edges){
        m=mod;n=count;full=(1u<<m)-1;
#ifdef QUICK
        for(int i=0;i<3;i++)for(U s=1;s<1024;s++){
            int b=i*10+low(s);
            negative[i][s]=negative[i][s&(s-1)]|(b<m?(1u<<((m-b)%m)):0);
        }
#endif
        forward.resize(edges.size());back.resize(edges.size());widths.resize(edges.size());
        for(int i=0;i<int(edges.size());i++){
            auto [u,v,s]=edges[i];
            incident[u].push_back({v,i});incident[v].push_back({u,i});
        }
        // Every incident of a participating vertex points to the other side.
        // For each step prefer the historically most frequent ordered pairs.
    }
    int configure(const vector<Edge>& edges){
        proof.clear();budget.nodes=0;
        fill(score,score+n,0);
        for(int i=0;i<int(edges.size());i++){
            auto [u,v,s]=edges[i];
            assert(s);
            back[i]=s;
#ifdef QUICK
            U neg=negative[0][s&1023]|negative[1][(s>>10)&1023]|negative[2][s>>20];
#else
            U neg=0;
            for(U b=s;b;b&=b-1)neg|=1u<<((m-low(b))%m);
#endif
            forward[i]=neg;
            int w=widths[i]=size_of(s);
            int k=5000/(w*w);
            score[u]+=k;score[v]+=k;
        }
        int root=0,best=-1;
        for(int i=0;i<n;i++){
            int weight=score[i];
            if(order)for(auto a:incident[i])weight+=(score[i]+score[a.opposite])/widths[a.index];
            if(weight>best){best=weight;root=i;}
        }
        return root;
    }
    U rotate(U set,int shift)const{return ((set<<shift)|(set>>(m-shift)))&full;}
    bool branch(Domains d,int initial){
        budget.tick();
        if(budget.nodes>4000000)throw Cap{};
#ifdef QUICK
        int stack[3][N],len[3]{};
        bool seen[N]{};
        stack[0][len[0]++]=initial;seen[initial]=true;
        while(len[0]||len[1]||len[2]){
            int k=len[0]?0:(len[1]?1:2);
            int i=stack[k][--len[k]];seen[i]=false;
#else
        int stack[N],len=1;bool seen[N]{};
        stack[0]=initial;seen[initial]=true;
        while(len){
            int i=stack[--len];seen[i]=false;
#endif
            int w=size_of(d[i]);
            for(auto arc:incident[i]){
                int j=arc.opposite;
                int a=arc.index;
                if(w+widths[a]>m)continue;
                U old=d[j],out=0;
                U delta=i<j?forward[a]:back[a];
                U choices=d[i];
                if(w>widths[a])swap(delta,choices);
                for(;choices;choices&=choices-1){
                    out|=rotate(delta,low(choices));
                    if(!(old&~out))break;
                }
                U now=old&out;
                if(!now){proof.push_back(0);return false;}
                if(now!=old){
                    d[j]=now;
#ifdef QUICK
                    if(!seen[j]){
                        int r=size_of(now);int l=r==1?0:(r<=4?1:2);
                        seen[j]=true;stack[l][len[l]++]=j;
                    }
#else
                    if(!seen[j]){seen[j]=true;stack[len++]=j;}
#endif
                }
            }
        }
        int best=-1,size=m+1,weight=-1;
        for(int i=0;i<n;i++){
            int w=size_of(d[i]);
            if(w<=1||w>size||incident[i].empty())continue;
            int z=score[i];
            for(auto a:incident[i]){
                int t=size_of(d[a.opposite]);
                if(t>1)z+=12000/t;
            }
            if(w<size||z>weight){best=i;size=w;weight=z;}
        }
        if(best<0){answer=d;return true;}
        proof.push_back(best+1);
        for(U b=d[best];b;b&=b-1){
            d[best]=b&-b;
            if(branch(d,best))return true;
        }
        return false;
    }
};
struct Compiled{
    struct Event {
        int p;
        U permit[30];
    };
    vector<vector<Event>> physical;
    vector<Edge> first,second;
    Cell::RowSet allow{};
    int reset=0;
    void prepare(Cell& c,const List& cols){
        Cell::RowSet emissions;
        c.tables(cols,allow,emissions);
        int m=c.m;
        map<pair<int,int>,vector<Event>> raw;
        U starts=(1u<<(m+1))-1;
        for(int p=0;p<int(c.wires.size());p++){
            auto& w=c.wires[p];
            int g=c.f==1?c.deck[0]:w[2],h=-1;
            for(int i=c.f;i<int(w.size());i++){
                int t=i-c.f;
                if(c.omitted[t]){h=g;g=w[i];continue;}
                List deck=c.deck;
                deck.erase(find(deck.begin(),deck.end(),g));
                U rows=0;
                for(int r=0;r<=m;r++)for(int x:cols)if(deck[c.Q[r][x]]==w[i])rows|=1u<<r;
                if(!t)starts&=rows;
                else{
                    Event ev{};ev.p=p;
#ifdef DELAYS
                    for(int d=0;d<c.f+2;d++)for(int v=0;v<m;v++)
                        if(rows>>((c.tape[t-1+d]+v)%m)&1)ev.permit[d]|=1u<<v;
#else
                    for(int d=0;d<m;d++)for(int v=0;v<m;v++)
                        if(rows>>((c.tape[t]+d+v)%m)&1)ev.permit[d]|=1u<<v;
#endif
                    raw[{g,h}].push_back(ev);
                }
                h=g;g=w[i];
            }
        }
        assert(starts);reset=low(starts);
        assert(raw.size()==c.groups.size());
        for(auto& group:c.groups){
            int g=group[0].g,h=group[0].h;
            first.push_back({g,h+M,0});
            physical.push_back(raw.at({g,h}));
        }
        second=first;
        reverse(second.begin(),second.end());
    }
    void inverse(Cell& c,const Bias& bias){
        for(int i=0;i<int(first.size());i++){
            U permitted=c.full;
            for(auto o:c.groups[i]){
                U s=allow[o.y]&c.full;
#ifdef DELAYS
                int shift=c.tape[o.t+bias[o.p]-1];
#else
                int shift=(c.tape[o.t]+bias[o.p])%c.m;
#endif
                permitted&=(s>>shift)|(s<<(c.m-shift));
            }
            first[i].mask=permitted;
        }
    }
    void direct(Cell& c,const Bias& bias){
        for(int i=int(physical.size())-1;i>=0;i--){
            U permitted=c.full;
            for(auto& ev:physical[i])permitted&=ev.permit[bias[ev.p]];
            assert(permitted==first[i].mask&&permitted);
            second[second.size()-1-i].mask=permitted;
        }
    }
};
int test(Graph& graph,const vector<Edge>& edges,const vector<Edge>& check,int& anchor,
         double cap,double &ta,double &tb,long long& verified,Compiled* compiled=nullptr,
         Cell* cell=nullptr,const Bias* bias=nullptr){
    double t=now(),mid=t;
#ifdef QUICK
    auto &verifier=graph.checker;
    verifier.budget={};
#else
    Replay verifier(graph.proof);
#endif
    int status=-1;
    graph.budget.end=t+cap;
    try{
        if(compiled)compiled->inverse(*cell,*bias);
        anchor=graph.configure(edges);
        Domains start;start.fill(graph.full);start[anchor]=1;
        bool sat=graph.branch(start,anchor);
        mid=now();
        if(mid>t+cap)throw Cap{};
        verifier.budget.end=mid+cap;
        if(compiled)compiled->direct(*cell,*bias);
        if(!sat){
#ifdef QUICK
            verifier.prepare(graph.m,graph.n,check,graph.proof);
            // Exactly one pinned variable, by translation of both tables.
            verifier.read(start,anchor);
#else
            verifier.n=graph.n;verifier.m=graph.m;
            verifier.init(check,{anchor});
            verifier.read(start);
#endif
            assert(verifier.cursor==graph.proof.size());
        }else{
            for(auto e:check)assert((e.mask>>((low(graph.answer[e.u])+graph.m-low(graph.answer[e.v]))%graph.m))&1);
        }
        if(now()<=mid+cap)status=sat;
    }catch(Cap&){if(!verifier.budget.end)mid=now();}
    ta+=mid-t;tb+=now()-mid;
    verified+=verifier.budget.nodes;
    return status;
}
Big pack(const Bias& norm){
    Big word=0;
    for(int i=1;i<9;i++)word=word*32+norm[i];
    return word;
}
Bias unpack(Big word){
    Bias norm{};
    for(int i=8;i>0;i--){norm[i]=word&31;word>>=5;}
    return norm;
}
#ifndef DELAYS
int main(){
    int mode,m,f,k,lo,order;
    double cap,limit;
    while(scanf("%d%d%d%d%d%d%lf%lf",&mode,&m,&f,&lo,&k,&order,&cap,&limit)==8){
        if(!mode){
            vector<Edge> edges(k);
            for(auto& e:edges){int r=scanf("%d%d%u",&e.u,&e.v,&e.mask);assert(r==3&&e.u<e.v);}
            Graph g;g.order=order;g.init(m,f,edges);
            int root;double a=0,b=0;long long verified=0;
            int ok=test(g,edges,edges,root,1,a,b,verified);
            printf("%d %lld %lld\n",ok,g.budget.nodes,verified);fflush(stdout);
            continue;
        }
        double t=now();
        List cols(m);
        for(int& x:cols){int ok=scanf("%d",&x);assert(ok==1);}
        Cell c;c.read(m,f);
        Constraints a{},b{};
        a.input(c,cols,false);b.input(c,cols,true);
        Menu A,B;
        array<vector<Big>,10> left,right;
        A.run(a,0,k,3.,[&](const Bias& norm,int width){
            if(width>=lo)left[width].push_back(pack(norm));
        });
        B.run(b,1,k,3.,[&](const Bias& norm,int width){
            if(width>=lo)right[width].push_back(pack(norm));
        });
        assert(A.result.complete&&B.result.complete);
        long long total=0;
        for(int i=lo;i<=k;i++){
            sort(left[i].begin(),left[i].end());
            sort(right[i].begin(),right[i].end());
            assert(left[i]==right[i]&&adjacent_find(left[i].begin(),left[i].end())==left[i].end());
            total+=left[i].size();
        }
        if(mode==2){
            unsigned long long specific;int ok=scanf("%llu",&specific);assert(ok==1);
            auto it=find(left[lo].begin(),left[lo].end(),specific);
            assert(it!=left[lo].end()&&lo==k);
            left[lo]={specific};total=1;
        }
        if(mode==3){
            int count;int ok=scanf("%d",&count);assert(ok==1&&lo==k);
            List ids(count);vector<Big> selected;
            for(auto& x:ids){ok=scanf("%d",&x);assert(ok==1);selected.push_back(left[lo].at(x));}
            left[lo]=selected;total=count;
        }
        Graph graph;
        Compiled compiled;
        if(total){
            compiled.prepare(c,cols);
            graph.init(m,M*2,compiled.first);graph.order=order;
        }
        double init=now()-t,sa=0,sb=0;
        for(int width=lo;width<=k;width++){
            long long nodes=0,verified=0;
            int done=0,unsat=0,yes=0,unknown=0,branched=0;
            for(Big word:left[width]){
                if(init+max(sa,sb)>cap)break;
                Bias norm=unpack(word);
                int anchor=0;
                int status=test(graph,compiled.first,compiled.second,anchor,limit,sa,sb,verified,&compiled,&c,&norm);
                nodes+=graph.budget.nodes;
                if(!status){
                    unsat++;branched+=graph.budget.nodes>1;
                }else if(status==1){
                    yes++;
                    for(int p=0;p<9;p++)c.second[p]=norm[p];
                    c.replay(cols,c.tape,compiled.reset,graph.answer);
                }else{
                    printf("cap %d %d\n",width,done);unknown++;
                }
                done++;
            }
            printf("width %d %zu %d %d %d %d %d %lld %lld\n",width,left[width].size(),
                done,unsat,yes,unknown,branched,nodes,verified);
        }
        printf("seconds %.7f %.7f %.7f %.7f\n",init,sa,sb,now()-t);fflush(stdout);
    }
}
#endif
