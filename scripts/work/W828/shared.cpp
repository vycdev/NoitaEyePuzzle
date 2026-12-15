// Use W753's history grid and W828's last-sum method for surviving cells.
#define main wide_entry
#include "wide.cpp"
#undef main

struct Cluster {int group,pos,w;};
struct Frontier {int m=0;Cluster v[5];};
using Equal=array<array<int,9>,9>;
vector<Equal> lcp;
const Equal *common;
[[maybe_unused]] constexpr int FULL=511;

struct Shared {
    unsigned choices=0;
    bool solve(Frontier live,Bits used) {
        if(!live.m) return true;
        Cluster node=live.v[--live.m];
        int p0=node.pos, w=node.w;
        int c=clockLaw==0?p0:clockLaw==1?p0-w:0;
        Bits legal=all;
        uint8_t occ[9][82];
        for(int i:priority[replay]) if(node.group>>i&1){
            int left=tr->len[i]-p0;
            if(!replay) {
                if(left>32) {
                    Bits hits=0;
                    for(int j=1;j<=32;j++) hits|=bits[(*mask)[c+j][tr->y[i][p0+j]]];
                    legal&=hits;
                }
                legal&=~bits[(*mask)[c][tr->y[i][p0]]];
            } else {
                int bound=min(33,left);
                memset(occ[i],bound,82);
                Bits can=left<=32?all:0;
                for(int j=bound-1;j>=0;j--){
                    int t=p0+j;
                    int z=(*mask)[clockLaw==2?j:t-(clockLaw==1?w:0)][tr->y[i][t]];
                    occ[i][z]=j;
                    if(j) can|=bits[z];else can&=~bits[z];
                }
                legal&=can;
            }
            if(!legal) return false;
        }
        while(legal) {
            if(choices>=LIMIT) throw Cap{};
            choices++;
            int b=low(legal);legal&=legal-1;
            Bits u=used;
            int active=0, stop[9];
            bool ok=true;
            for(int i:priority[replay]) if(node.group>>i&1){
                int j=0;
                if(!replay) {
                    while(p0+j<tr->len[i]) {
                        int z=(*mask)[c+j][tr->y[i][p0+j]];
                        if(z==b) break;
                        u|=bits[(82+z-b)%82];
                        ++j;
                    }
                } else {
                    j=occ[i][b];
                    assert(j>=1 && j<=32);
                    for(int k=j-1;k>=0;k--){
                        int x=(*mask)[c+k][tr->y[i][p0+k]];
                        u|=bits[(81+x-b)%82];
                    }
                }
                if(weight(u)>36){ok=false;break;}
                if(p0+j+1<tr->len[i]) {
                    stop[i]=p0+j+1;
                    active|=1<<i;
                }
            }
            if(!ok) continue;
            Frontier next=live;
            while(active) {
                int i=__builtin_ctz(active);
                int merged=1<<i;
                active&=active-1;
                for(int other=active;other;other&=other-1){
                    int j=__builtin_ctz(other);
                    bool same=!replay?(*common)[i][j]>=stop[i]:
                        (stop[i]==stop[j] && equal(tr->y[i]+p0,tr->y[i]+stop[i],tr->y[j]+p0));
                    if(same) merged|=1<<j;
                }
                active&=~merged;
                if(merged!=(1<<i)){
                    assert(next.m<5);
                    next.v[next.m++]={merged,stop[i],w+1};
                }
            }
            if(solve(next,u)) return true;
        }
        return false;
    }
};

struct Results {
    uint64_t cases=0, tried=0, passed=0, unknown=0, fallback=0;
    uint64_t finalYes=0, finalCap=0, most=0, mostFallback=0;
    uint64_t signature=0;
    void print() {
        cout<<"summary "<<cases<<" "<<tried<<" "<<passed<<" "<<unknown<<" "<<fallback
            <<" "<<finalYes<<" "<<finalCap<<" "<<most<<" "<<mostFallback<<" "<<signature<<"\n";
    }
};
Results results[25];

void screen(int i,int start,int stride,int typ,int law,bool control=false) {
    tr=&traces[i];
    common=&lcp[i];clockLaw=law;
    Results &z=results[typ<0?24:(stride-81)*12+3*typ+law];
    ++z.cases;
#ifdef PAIRED
    Search s;
    pairedCharts=true;
    int a=decide(s,-1),final=0;
    pairedCharts=false;
#else
    Shared s;
    Frontier root;root.m=1;root.v[0]={FULL,0,0};
    int a=0, final=0;
    try{a=s.solve(root,0);}catch(Cap&){a=-1;}
#endif
    z.tried+=s.choices;
    z.most=max(z.most,uint64_t(s.choices));
    z.passed+=a>0;
    z.unknown+=a<0;
    if(a) {
        Search refine;
        final=decide(refine,-1);
        z.fallback+=refine.choices;
        z.mostFallback=max(z.mostFallback,uint64_t(refine.choices));
        z.finalYes+=final>0;
        z.finalCap+=final<0;
    }
    z.signature=z.signature*1000003u+uint64_t((a+1)*3+final+2);
    if(control || final)
        cout<<"row "<<i<<" "<<start<<" "<<stride<<" "<<typ<<" "<<law<<" "<<a<<" "<<final<<"\n";
}

int main(int argc,char **argv){
    assert(argc==5);
    replay=stoi(argv[1]);
    int start=stoi(argv[2]),end=stoi(argv[3]);
    until=stod(argv[4]);
    setup();
    int count;
    cin>>count;
    traces.resize(count);lcp.resize(count);
    for(int k=0;k<count;k++){
        Trace &t=traces[k];
        cin>>t.lo>>t.hi;
        for(int i=0;i<9;i++){
            cin>>t.len[i]; assert(0<t.len[i] && t.len[i]<=136);
            for(int j=0;j<t.len[i];j++){
                int x;cin>>x;assert(0<=x && x<82);t.y[i][j]=x;
            }
        }
        for(int i=0;i<9;i++) for(int j=0;j<9;j++){
            int h=0;
            while(h<t.len[i] && h<t.len[j] && t.y[i][h]==t.y[j][h]) h++;
            lcp[k][i][j]=h;
        }
    }
    Mask identity;
    identity.fill(id);
    mask=&identity;
    if(start<0){
        int i,s,stride,typ,law;
        while(cin>>i>>s>>stride>>typ>>law){
            compose(s,stride);
            mask=typ<0?&identity:&masks[typ];
            screen(i,s,stride,typ,law,true);
            if(elapsed()>until)return 2;
        }
    } else {
        if(start==9)for(int i=0;i<count;i++) screen(i,0,0,-1,0);
        for(int a=start;a<end;a++){
            if(elapsed()>until-2){cout<<"cap "<<a<<endl;break;}
            for(int stride=81;stride<=82;stride++){
                compose(a,stride);
                for(int typ=0;typ<4;typ++){
                    mask=&masks[typ];
                    for(int i=0;i<count;i++) if(traces[i].lo<=a && a<=traces[i].hi)
                        for(int law=0;law<3;law++) screen(i,a,stride,typ,law);
                }
            }
            if(a%500==0 || a==end-1) cout<<"block "<<a<<" "<<elapsed()<<endl;
        }
    }
    for(auto &z:results) z.print();
    cout<<"cpu "<<elapsed()<<endl;
}
