// Follow-up 7: marker and ordinary letters may share ranks. No first-hit rule.
#include "histories.hpp"
using Reach=array<Bits,9>;
constexpr Bits all=(Bits(1)<<82)-1, done=Bits(1)<<127;
int k, deepest;
unsigned expanded;
void enter(int w) {
    if(expanded==LIMIT) throw Cap{};
    ++expanded;
    deepest=max(w,deepest);
}

// A. First intersect marker supports. Then for each candidate replay all
// live starts, forming every possible end, even after an earlier hit.
bool join(const Reach &at,int w) {
    Bits legal=all;
    constexpr int order[]={0,6,3,4,5,1,7,2,8};
    for(int i:order) if(at[i]) {
        Bits possible=0;
        for(Bits options=at[i];options;options&=options-1) {
            int p=low(options);
            int c=clockLaw==0?p:(clockLaw==1?p-w:0);
            for(int j=1;j<=k;j++)
                possible|=bits[(*mask)[c+j][tr->y[i][p+j]]];
        }
        legal &= possible;
        if(!legal) {enter(w);return false;}
    }
    bool any=false;
    for(Bits options:at) any|=(options!=0);
    if(!any) return true;
    enter(w);
    while(legal) {
        int terminal=low(legal);
        legal&=legal-1;
        Reach after{};
        for(int i=0;i<9;i++) if(at[i]) {
            Bits ends=0;
            bool shortSuffix=false;
            for(Bits starts=at[i];starts && !shortSuffix;starts&=starts-1) {
                int p=low(starts);
                for(int j=1;j<=k;j++) {
                    int t=p+j;
                    int c=clockLaw==0?t:(clockLaw==1?t-w:j);
                    if((*mask)[c][tr->y[i][t]]!=terminal) continue;
                    if(tr->len[i]-t-1<=k) {shortSuffix=true;break;}
                    ends|=Bits(1)<<(t+1);
                }
            }
            if(!shortSuffix) after[i]=ends;
        }
        if(join(after,w+1)) return true;
    }
    return false;
}

// B. Form each panel's reachability table by end event. On clocks t and t-w
// merge overlapping intervals; on clock j retain the individual origins.
bool intervals(const Reach &at,int w) {
    Bits next[9][82];
    Bits live=all;
    bool any=false;
    for(int i=8;i>=0;i--) if(at[i]!=done) {
        any=true;
        Bits observed=0;
        int previous=-1;
        for(Bits starts=at[i];starts;starts&=starts-1) {
            int left=low(starts);
            int first=clockLaw==2?left+1:max(left+1,previous+1);
            previous=left+k;
            for(int t=previous;t>=first;t--) {
                int index=clockLaw==2?t-left:t-(clockLaw==1?w:0);
                int marker=(*mask)[index][tr->y[i][t]];
                Bits dest=t+1+k>=tr->len[i]?done:Bits(1)<<(t+1);
                if(observed&bits[marker]) next[i][marker]|=dest;
                else {
                    next[i][marker]=dest;
                    observed|=bits[marker];
                }
            }
        }
        live&=observed;
        if(!live) {enter(w);return false;}
    }
    if(!any) return true;
    enter(w);
    while(live) {
        int b=low(live);
        live&=live-1;
        Reach out;
        for(int i=8;i>=0;i--)
            out[i]=(at[i]==done || (next[i][b]&done))?done:next[i][b];
        if(intervals(out,w+1)) return true;
    }
    return false;
}

struct Counts {
    long long total=0,passed=0,caps=0,states=0,depth[70]={};
} stats[25];
Mask identity;
void query(int group,int index,int t,int stride,int typ,int law,bool control) {
    tr=&traces[index];
    clockLaw=law;
    mask=typ<0?&identity:&masks[typ];
    Counts &st=stats[group];
    st.total++;
    Reach start;
    expanded=deepest=0;
    for(int i=0;i<9;i++) start[i]=tr->len[i]<=k?(replay?done:0):1;
    int ok;
    try {
        ok=replay?intervals(start,0):join(start,0);
    } catch(Cap&) {ok=-1;}
    st.states+=expanded;
    if(ok==1) st.passed++;
    if(ok<0) st.caps++;
    if(ok==0) st.depth[deepest]++;
    if(ok!=0 || control)
        cout<<"case "<<index<<' '<<t<<' '<<stride<<' '<<typ<<' '<<law<<' '<<ok<<'\n';
}

int main(int argc,char **argv) {
    assert(argc==3);
    replay=stoi(argv[1]);
    bool control=stoi(argv[2]);
    setup();
    identity.fill(id);
    int nr;
    cin>>nr;
    traces.resize(nr);
    for(auto &t:traces) {
        cin>>t.lo>>t.hi;
        for(int i=0;i<9;i++) {
            cin>>t.len[i]; assert(t.len[i]<=136);
            for(int j=0;j<t.len[i];j++) {
                int v; cin>>v;
                assert(v>=0 && v<82);
                t.y[i][j]=v;
            }
        }
    }
    if(control) {
        int i,s,stride,typ,law;
        while(cin>>i>>s>>stride>>typ>>law>>k) {
            for(int h:traces[i].len) assert(h-k<127 && h/(k+1)<70);
            if(typ>=0) compose(s,stride);
            query(0,i,s,stride,typ,law,true);
        }
    } else {
        k=32;
        for(int i=0;i<nr;i++) query(24,i,0,0,-1,0,false);
        for(int s=9;s<=LAST;s++) {
            if(clock()>1490.*CLOCKS_PER_SEC) {
                cout<<"cap "<<s<<endl;
                break;
            }
            for(int stride=81;stride<=82;stride++) {
                compose(s,stride);
                for(int typ=0;typ<4;typ++) {
                    for(int i=0;i<nr;i++) if(s>=traces[i].lo && s<=traces[i].hi)
                        for(int law=0;law<3;law++)
                            query((stride-81)*12+3*typ+law,i,s,stride,typ,law,false);
                }
            }
            if(s%250==0 || s==LAST) cout<<"block "<<s<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
        }
    }
    for(auto &st:stats) {
        cout<<"summary "<<st.total<<" "<<st.caps<<" "<<st.passed<<" 0 0 "<<st.states<<" 0 0";
        for(auto v:st.depth) cout<<" "<<v;
        cout<<"\n";
    }
    cout<<"cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
