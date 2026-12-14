// B restriction. Enumerate cyclic turn alphabets and all row choices.
// Two independent encodings of per-site feasibility, row updates and alphabet listing.
// 0: backward counts from endpoint, masks of individually placed visits.
// 1: forward prefix from endpoint, compiled row-pair constraints on relative turn.
#include <vector>
#include <array>
#include <algorithm>
#include <numeric>
#include <ctime>
#include <cstdio>
#include <cassert>
#include <cstdint>
using namespace std;
using U=uint64_t;
const int n=82,P=2147483647;
const U ALL=(U(1)<<56)-1;
const int scale=1000000;
int cost(U a){assert(a);return scale/(64-__builtin_clzll(a));}
int N,R,alt,K,limit=37,fixedmode;
struct Visit{int g,y,s;};
vector<Visit> in;
vector<int> row[83];
int seq[83],cnt;
U unary[1200],pairmask[1200][1200];
int price0,score[83],maxdepth;
U dom[82];
struct Rule{int y;U keep;};
vector<Rule> alone[83],rel[83][83][82];
int choices[83],alphabet[3];
int placed[82][1200],len[82];
long long branches,closed;
double deadline;
bool cutoff;
void prepare(){
    // Route 0: directly count members on a nested half-open arc.
    // Route 1: a prefix at n-y includes b. Compare the count to anchors
    // (1,1) and (82,m). A gap can contain between zero and its length.
    vector<array<int,57>> a(N);
    for(int i=0;i<N;i++){
        auto v=in[i];
        row[v.g].push_back(i);
        for(int m=1;m<=56;m++){
            if(!alt){
                int o=R?((m-1LL)*v.s+P/2)/P:1LL*m*v.s/P;
                a[i][m]=o;
                if(o<=v.y && m-1-o<=81-v.y)unary[i]|=U(1)<<(m-1);
            }else{
                int h=m-(R?((2LL*(m-1)*v.s+P)/(2LL*P)):1LL*v.s*m/P);
                a[i][m]=h;
                if(1<=h && h<=82-v.y && m-h<=v.y && h<=m)unary[i]|=U(1)<<(m-1);
            }
        }
        for(int j=0;j<i;j++){
            U valid=0;
            for(int m=1;m<=56;m++){
                int dx=v.y-in[j].y,dh=a[i][m]-a[j][m];
                bool ok=!alt?(dx>=0?0<=dh && dh<=dx:dx<=dh && dh<=0):
                    dh*dx<=0 && abs(dh)<=abs(dx);
                if(ok)valid|=U(1)<<(m-1);
            }
            pairmask[i][j]=pairmask[j][i]=valid;
        }
    }
    for(int g=0;g<=82;g++)if(!row[g].empty()){
        int val=0;
        for(int y=0;y<82;y++){
            U u=ALL;
            for(int i:row[g])if(in[i].y==y){
                u&=unary[i];
                for(int j:row[g])if(j<i && in[j].y==y)u&=pairmask[i][j];
            }
            if(u!=ALL)alone[g].push_back({y,u});
            val+=cost(u)-cost(ALL);
        }
        score[g]=val+int(row[g].size())*(alt?240000:300000);
        seq[cnt++]=g;
    }
    sort(seq,seq+cnt,[](int g,int h){return score[g]==score[h]?(alt?g<h:g>h):score[g]>score[h];});
    if(alt)for(int i=0;i<cnt;i++)for(int j=0;j<cnt;j++){
        int g=seq[i],h=seq[j];
        for(int x:row[g])for(int z:row[h]){
            int diff=(in[z].y-in[x].y+82)%82;
            U mask=pairmask[x][z]&unary[x]&unary[z];
            if(mask!=(unary[x]&unary[z]))rel[g][h][diff].push_back({in[x].y,mask});
        }
    }
}
struct Change{int b;U old;};
// Choose a new permutation of unassigned rows at a small prefix only.
// Scores affect exploration order, never the numerical pruning test.
struct Ordering{
    bool active;
    int start;
    int prior[83];
    Ordering(int d):active(K==3 && d==5),start(d){
        if(!active)return;
        copy(seq+d,seq+cnt,prior+d);
        int values[83];
        for(int j=d;j<cnt;j++){
            int g=seq[j],sum=0,least=82*scale;
            for(int k=0;k<K;k++){
                int f=alphabet[k],inc=0;
                for(int x:row[g]){
                    int b=(in[x].y+f)%82;
                    U w=dom[b]&unary[x];
                    if(w!=1)for(int i=0;i<len[b];i++)w&=pairmask[x][placed[b][i]];
                    inc+=cost(w)-cost(dom[b]);
                }
                least=min(least,inc);sum+=inc;
            }
            values[g]=sum+least+int(row[g].size())*320000;
        }
        sort(seq+d,seq+cnt,[&](int a,int b){return values[a]>values[b];});
    }
    ~Ordering(){if(active)copy(prior+start,prior+cnt,seq+start);}
};
bool primary(int d,int lb){
    if(d==cnt)return true;
    Ordering reorder(d);
    int g=seq[d];maxdepth=max(maxdepth,d+1);
    Change undo[1200];
    for(int k=0;k<K;k++){
        if(((++branches)&16383)==0 && double(clock())/CLOCKS_PER_SEC>=deadline){cutoff=true;return true;}
        int f=fixedmode ? g%K : alphabet[k],total=lb,done=0;
        for(int x:row[g]){
            int b=(in[x].y+f)%82;
            U w=dom[b]&unary[x];
            if(w!=1)for(int i=0;i<len[b];i++)w&=pairmask[x][placed[b][i]];
            undo[done++]={b,dom[b]};
            total+=cost(w)-cost(dom[b]);dom[b]=w;
            placed[b][len[b]++]=x;
            if(total>limit*scale)break;
        }
        if(total>limit*scale)closed++;
        else if(primary(d+1,total))return true;
        while(done){
            auto r=undo[--done];
            len[r.b]--;dom[r.b]=r.old;
        }
    }
    return false;
}
bool secondary(int d,int lb){
    if(d==cnt)return true;
    Ordering reorder(d);
    int g=seq[d];maxdepth=max(maxdepth,d+1);
    Change undo[1200];
    for(int k=K-1;k>=0;k--){
        if(((++branches)&16383)==0 && double(clock())/CLOCKS_PER_SEC>=deadline){cutoff=true;return true;}
        int f=fixedmode ? g%K : alphabet[k],total=lb,done=0;
        choices[d]=f;
        auto apply=[&](const vector<Rule>&rr){
            for(auto r:rr){
                int e=(f+r.y)%82;
                U old=dom[e],updated=old&r.keep;
                if(updated!=old){
                    undo[done++]={e,old};
                    total+=cost(updated)-cost(old);dom[e]=updated;
                }
            }
        };
        apply(alone[g]);
        for(int j=0;j<d && total<=limit*scale;j++)
            apply(rel[g][seq[j]][(f-choices[j]+82)%82]);
        if(total>limit*scale)closed++;
        else{
            if(d<5 && K==3)for(int x:row[g]){
                int b=(in[x].y+f)%82;
                placed[b][len[b]++]=x;
            }
            if(secondary(d+1,total))return true;
            if(d<5 && K==3)for(int x:row[g])--len[(in[x].y+f)%82];
        }
        while(done){auto r=undo[--done];dom[r.b]=r.old;}
    }
    return false;
}
int main(){
    double budget;
    int fixed;
    int ok=scanf("%d%d%d%d%lf%d",&N,&R,&alt,&K,&budget,&fixed);assert(ok==6);
    fixedmode=fixed;deadline=double(clock())/CLOCKS_PER_SEC+budget;
    in.resize(N);
    for(auto &x:in){ok=scanf("%d%d%d",&x.g,&x.y,&x.s);assert(ok==3);}
    prepare();
    fill(dom,dom+82,ALL);
    vector<array<int,3>> schedule;
    if(fixed) schedule.push_back({0,1,2});
    else if(K==2){
        for(int i=1;i<=41;i++)schedule.push_back({0,alt?82-i:i,0});
    }else if(!alt){
        // Pick lexicographically least pair among translations containing 0.
        for(int x=1;x<81;x++)for(int y=x+1;y<82;y++){
            auto a=make_pair(x,y);
            if(a<=make_pair(y-x,82-x) && a<=make_pair(82-y,82-y+x))schedule.push_back({0,x,y});
        }
    }else{
        // Ordered gaps around a circle, put the greatest gap at the cut.
        for(int u=1;u<81;u++)for(int v=1;v<82-u;v++){
            int w=82-u-v;
            if(w>=u && w>v)schedule.push_back({0,u,u+v});
        }
    }
    if(!fixed)assert(schedule.size()==(K==2?41:1080));
    int completed=0;
    for(auto a:schedule){
        copy(a.begin(),a.end(),alphabet);
        if(alt?secondary(0,82*cost(ALL)):primary(0,82*cost(ALL)))break;
        completed++;
    }
    printf("%d %zu %d %d %lld %lld %.6f\n",completed,schedule.size(),int(cutoff),maxdepth,branches,closed,double(clock())/CLOCKS_PER_SEC);
}
