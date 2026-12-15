// Extended W753 histories, W828 word sum. Input and mask conventions from gaps.cpp.
#include "../W753/histories.hpp"
#include <cstring>
#include <string>

constexpr Bits all=(Bits(1)<<82)-1;
constexpr int priority[2][9]={{0,3,4,5,6,1,2,7,8},{8,5,4,3,2,7,6,1,0}};
// -2 means choose a constant slope on the first unequal-sum transition.
// -1 lets it vary at every ordinal. A nonnegative value fixes it.
bool pairedCharts=false;
double elapsed(){return double(clock())/CLOCKS_PER_SEC;}

struct Search {
    unsigned choices=0, nodes=0;
    int depth=0;
    bool visit(const Pos &at,const Pos &h,int w,Bits used,int fixedA) {
        if(at==tr->len) return true;
        nodes++;
        depth=max(depth,w);
        // A scans forward into a set, B fills first-occurrence indices backwards.
        int order[9], n=0, hp=0;
        bool common=true;
        uint8_t hit[9][82];
        Bits valid[9], same=all;
        for(int i:priority[replay]) {
            int t=at[i], left=tr->len[i]-t;
            if(!left) continue;
            order[n++]=i;
            if(n==1) hp=h[i];
            else if(hp!=h[i]) common=false;
            int c=clockLaw==0?t:(clockLaw==1?t-w:0);
            Bits legal;
            if(!replay) {
                legal=all;
                if(left>32) {
                    legal=0;
                    for(int j=1;j<=32;j++) legal|=bits[(*mask)[c+j][tr->y[i][t+j]]];
                }
                legal&=~bits[(*mask)[c][tr->y[i][t]]];
            } else {
                int bound=min(left,33);
                memset(hit[i],bound,82);
                legal=left<=32?all:0;
                for(int j=bound-1;j>=0;--j) {
                    int z=(*mask)[clockLaw==2?j:(t+j-(clockLaw==1?w:0))][tr->y[i][t+j]];
                    hit[i][z]=j;
                    if(j) legal|=bits[z]; else legal&=~bits[z];
                }
            }
            valid[i]=legal;
            if(h[i]==hp) {
                same&=legal;
                if(!same) return false;
            }
        }
        // If H is common among active panels, absorb aH into k.
        int first=common?0:max(fixedA,0);
        int last=common||fixedA>=0?first:81;
        for(int a=first;a<=last;a++) {
            Bits can=same;
            // A indexes the candidates by common digit, B by first panel's shift.
            if(!common) {
                if(!replay) {
                    for(int j=0;j<n && can;j++) {
                        int i=order[j], b=a*h[i]%82;
                        Bits rotated=(valid[i]>>b)|((valid[i]<<(82-b))&all);
                        can=(j==0?rotated:(can&rotated));
                    }
                } else {
                    for(int j=1;j<n && can;j++) {
                        int i=order[j];
                        if(h[i]==hp) continue;
                        int d=(82+h[i]-hp)*a%82;
                        Bits keep=0;
                        while(can) {
                            int z=low(can); can&=can-1;
                            int u=hit[i][(z+d)%82];
                            if(u && u<=32) keep|=bits[z];
                        }
                        can=keep;
                    }
                }
            }
            while(can) {
                if(choices>=LIMIT) throw Cap{};
                ++choices;
                int key=low(can);
                can&=can-1;
                Pos next=at, hist={};
                Bits u=used;
                bool ok=true;
                for(int idx=0;idx<n;idx++) {
                    int i=order[idx], p0=at[i], t=p0;
                    if(!replay) {
                        int b=(key+a*h[i])%82;
                        int c=clockLaw==2?0:t-(clockLaw==1?w:0);
                        while(t<tr->len[i]) {
                            int z=(*mask)[c++][tr->y[i][t++]];
                            if(z==b) break;
                            int x=(82+z-b)%82;
                            hist[i]+=x;
                            u|=bits[x];
                        }
                        next[i]=t;
                        hist[i]%=82;
                    } else {
                        int b=(key+a*(82+h[i]-hp))%82;
                        int count=hit[i][b];
                        assert(count>0 && count<=32);
                        int sum=count*(82-b);
                        for(int j=count-1;j>=0;j--) {
                            int s=p0+j;
                            int v=(*mask)[clockLaw==2?j:s-(clockLaw==1?w:0)][tr->y[i][s]];
                            sum+=v;
                            u|=bits[(v+81-b)%82]; // use a rotated bit set
                        }
                        hist[i]=sum%82;
                        next[i]=min(tr->len[i],p0+count+1);
                    }
                    if(weight(u)>36) {ok=false;break;}
                }
                int child=fixedA==-2 && !common?a:fixedA;
                if(ok && visit(next,hist,w+1,pairedCharts && (w%2)?0:u,child)) return true;
            }
        }
        return false;
    }
};

struct Totals {
    uint64_t cases=0, nodes=0, attempted=0, passes=0, caps=0, maxChoices=0;
    uint64_t depths[141]={};
    void print() {
        cout<<"total "<<cases<<" "<<nodes<<" "<<attempted<<" "<<passes<<" "<<caps<<" "<<maxChoices;
        for(auto x:depths) cout<<" "<<x;
        cout<<"\n";
    }
};
Totals cnt[25];
double until;
int decide(Search &s,int a) {
    try{return s.visit({},{},0,0,a);}
    catch(Cap&){return -1;}
}
void run(int i,int start,int stride,int typ,int law,bool control,int a=-1) {
    clockLaw=law;
    tr=&traces[i];
    int arm=typ<0?24:(stride-81)*12+typ*3+law;
    Totals &z=cnt[arm];
    Search s;
    int status=decide(s,a);
    z.cases++; z.nodes+=s.nodes; z.attempted+=s.choices;
    z.maxChoices=max(z.maxChoices,uint64_t(s.choices));
    z.depths[s.depth]++; z.passes+=status==1; z.caps+=status<0;
    if(status||control) {
        cout<<"case "<<i<<' '<<start<<' '<<stride<<' '<<typ<<' '<<law<<' '<<status<<" ";
        if(!control) {
            for(int b=0;b<82;b++) {
                Search q;
                int ok=decide(q,b);
                cout<<(ok<0?'?':ok?'Y':'N');
            }
        } else cout<<"-";
        cout<<"\n";
    }
}
int main(int argc,char **argv) {
    assert(argc==4 || argc==5);
    int from=argc==5?stoi(argv[4]):9;
    replay=stoi(argv[1]);
    bool control=stoi(argv[2]);
    until=stod(argv[3]);
    setup();
    int count;
    cin>>count;
    traces.resize(count);
    for(auto &t:traces) {
        cin>>t.lo>>t.hi;
        for(int i=0;i<9;i++) {
            cin>>t.len[i]; assert(0<t.len[i] && t.len[i]<=136);
            for(int j=0;j<t.len[i];j++) {
                int v; cin>>v; assert(v>=0 && v<82); t.y[i][j]=v;
            }
        }
    }
    Mask identity;
    identity.fill(id);
    mask=&identity;
    if(control) {
        int i,s,stride,typ,law,a;
        while(cin>>i>>s>>stride>>typ>>law>>a) {
            compose(s,stride);
            mask=&masks[typ];
            uint64_t audit=0;
            for(int t=0;t<136;t++)
                for(int z:(*mask)[t]) audit=audit*257+z;
            cout<<"mask "<<audit<<'\n';
            run(i,s,stride,typ,law,true,a);
            if(elapsed()>until) return 3;
        }
    } else {
        if(argc==4) for(int i=0;i<count;i++) run(i,0,0,-1,0,false);
        for(int absolute=from;absolute<=LAST;absolute++) {
            if(elapsed()>until-2) {cout<<"cap "<<absolute<<endl;break;}
            for(int stride=81;stride<=82;stride++) {
                compose(absolute,stride);
                for(int typ=0;typ<4;typ++) {
                    mask=&masks[typ];
                    for(int i=0;i<count;i++) {
                        if(absolute<traces[i].lo || absolute>traces[i].hi) continue;
                        for(int law=0;law<3;law++) run(i,absolute,stride,typ,law,false,argc==5?-2:-1);
                    }
                }
            }
            if(absolute%250==0 || absolute==LAST)
                cout<<"block "<<absolute<<' '<<elapsed()<<endl;
        }
    }
    for(auto &z:cnt) z.print();
    cout<<"cpu "<<elapsed()<<endl;
    return 0;
}
