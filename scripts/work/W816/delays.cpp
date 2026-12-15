#define DELAYS
#define QUICK
#include "biasrun.cpp"
using Shifts=array<U,5>;
using Rule=array<Shifts,9>;

// The first route extends a running intersection. The second checks every
// assigned panel in reverse order when a rule gets a new participant.
struct ClockMenu{
    int n,d;
    U full;
    vector<Rule> rules;
    vector<int> used[9];
    vector<U> remaining;
    vector<int> legal;
    Bias offset{};
    void add(const Rule& s){
        vector<int> incident;
        for(int p=0;p<n;p++){
            bool active=false;
            for(int j=0;j<d;j++)active|=s[p][j]!=full;
            if(active)incident.push_back(p);
        }
        if(incident.size()==1){
            int p=incident.front();
            if(all_of(s[p].begin(),s[p].begin()+d,[](U x){return x!=0;}))return;
        }
        for(int p:incident)used[p].push_back(int(rules.size()));
        rules.push_back(s);remaining.push_back(full);
    }
    void visit(int p,int code){
        if(p==n){legal.push_back(code);return;}
        for(int j=0;j<d;j++){
            bool ok=true;
            for(int z:used[p])if(!(rules[z][p][j]&remaining[z])){ok=false;break;}
            if(!ok)continue;
            U saved[1027];
            int i=0;
            for(int z:used[p]){
                saved[i++]=remaining[z];
                remaining[z]&=rules[z][p][j];
            }
            visit(p+1,code*d+j);
            i=0;
            for(int z:used[p])remaining[z]=saved[i++];
        }
    }
    void check(int p){
        if(p<0){
            int code=0;
            for(int i=0;i<n;i++)code=code*d+offset[i];
            legal.push_back(code);return;
        }
        U choices=(1u<<d)-1;
        for(int z:used[p]){
            U keep=full;
            for(int i=n-1;i>p;i--)keep&=rules[z][i][offset[i]];
            for(U b=choices;b;b&=b-1)if(!(rules[z][p][low(b)]&keep))choices&=~(b&-b);
            if(!choices)return;
        }
        for(;choices;choices&=choices-1){
            offset[p]=low(choices);
            check(p-1);
        }
    }
};
void compare(ClockMenu& a,ClockMenu& b){
    a.visit(0,0);b.check(b.n-1);
    sort(b.legal.begin(),b.legal.end());
    assert(a.legal==b.legal);
}
bool ready(Cell& c,const List& cols){
    U a=(1u<<(c.m+1))-1,b=a;
    Cell::RowSet D,R;
    c.tables(cols,D,R);
    for(int y:c.reset)a&=D[y];
    for(auto& w:c.wires){
        int g=c.f==1?c.deck[0]:w[2];
        if(g==w[c.f]){assert(c.forbidden);return false;}
        U valid=0;
        for(int r=0;r<=c.m;r++)for(int j:cols)
            if(c.physical[g][c.Q[r][j]]==w[c.f])valid|=1u<<r;
        b&=valid;
    }
    assert(a==b&&!c.forbidden);
    return a!=0;
}
void solve(Cell& c,const List& cols,double cap,int specific){
    double t=now();
    if(!ready(c,cols)){
        assert(specific<0);printf("reset %.7f\n",now()-t);return;
    }
    Compiled compiled;compiled.prepare(c,cols);
    ClockMenu s,r;
    s.n=r.n=9;s.d=r.d=c.f+2;s.full=r.full=c.full;
    for(int i=0;i<int(c.groups.size());i++){
        Rule a{},b{};
        for(int p=0;p<9;p++){a[p].fill(c.full);b[p].fill(c.full);}
        for(auto o:c.groups[i])for(int j=0;j<s.d;j++){
            U v=compiled.allow[o.y]&c.full;
            int k=c.tape[o.t+j-1];
            a[o.p][j]&=(v>>k)|(v<<(c.m-k));
        }
        for(auto& ev:compiled.physical[i])for(int j=0;j<s.d;j++)b[ev.p][j]&=ev.permit[j];
        assert(a==b);
        s.add(a);r.add(b);
    }
    compare(s,r);
    if(specific>=0){
        assert(binary_search(s.legal.begin(),s.legal.end(),specific));
        s.legal={specific};
    }
    Graph graph;graph.init(c.m,M*2,compiled.first);
    double a=0,b=0;
    int count=0,proof=0,yes=0,unknown=0;
    long long nodes=0,verified=0;
    for(int code:s.legal){
        if(now()-t-min(a,b)>=cap)break;
        Bias offsets{};
        int j=code;
        for(int p=8;p>=0;p--){offsets[p]=j%s.d;j/=s.d;}
        int anchor=0;
        int status=test(graph,compiled.first,compiled.second,anchor,specific>=0?2:min(0.5,cap),
                        a,b,verified,&compiled,&c,&offsets);
        nodes+=graph.budget.nodes;count++;
        if(status==0)proof++;
        else if(status<0)unknown++;
        else{
            yes++;
            for(int p=0;p<9;p++){
                auto& w=c.wires[p];
                for(int l=c.f;l<int(w.size());l++){
                    int g=l==1?c.deck[0]:w[l-1];
                    int h=l==2?c.deck[0]:(l>2?w[l-2]:0);
                    int row=l==c.f?compiled.reset:
                        (low(graph.answer[g])-low(graph.answer[M+h])+c.m+c.tape[l-c.f-1+offsets[p]])%c.m;
                    int hits=0;
                    for(int x:cols)hits+=w[l]==c.physical[g][c.Q[row][x]];
                    assert(hits==1);
                }
            }
        }
    }
    printf("rows %zu %d %d %d %d %lld %lld %.7f %.7f %.7f\n",s.legal.size(),count,proof,yes,unknown,
           nodes,verified,a,b,now()-t);
}
int main(){
    int m,f,specific;
    double cap;
    while(scanf("%d%d%d%lf",&m,&f,&specific,&cap)==4){
        if(m==0){
            ClockMenu a,b;
            a.n=b.n=f;a.d=b.d=specific;a.full=b.full=15;
            int n;int ok=scanf("%d",&n);assert(ok==1);
            while(n--){
                Rule s{};
                for(int p=0;p<f;p++)for(int j=0;j<specific;j++){ok=scanf("%u",&s[p][j]);assert(ok==1);}
                a.add(s);b.add(s);
            }
            compare(a,b);
            for(int v:a.legal)printf("%d ",v);
            puts("");
        }else{
            List cols(m);
            for(int& x:cols){int ok=scanf("%d",&x);assert(ok==1);}
            Cell c;c.read(m,f);
            solve(c,cols,cap,specific);
        }
        fflush(stdout);
    }
}
