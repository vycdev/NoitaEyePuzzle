// W753 Follow-up 4. Every deck stop, draw gap, mask variant and word clock.
// A: physical shuffle, forward composition, next-32 intersection.
// B: track inverse positions, inverse composition, filter earliest hits.
#include "histories.hpp"

struct Search {
    set<Pos> seen;
    unsigned expanded=0;
    int depth=0;
    unsigned remaining=LIMIT;
    void touch(int w) {
        if(expanded==remaining) throw Cap{};
        ++expanded;
        depth=max(depth,w);
    }
#include "free.hpp"
    bool walkA(Pos at,int w,Bits used) {
        if(at==tr->len) return true;
        touch(w);
        Bits legal=(Bits(1)<<82)-1;
        int offset=clockLaw==1 ? w : 0;
        for(int i=0;i<9;i++) {
            int t=at[i], left=tr->len[i]-t;
            if(!left) continue;
            int c=clockLaw==2?0:t-offset;
            if(left>32) {
                Bits can=0;
                for(int j=1;j<=32;j++) can|=bits[(*mask)[c+j][tr->y[i][t+j]]];
                legal&=can;
            }
            legal&=~bits[(*mask)[c][tr->y[i][t]]];
            if(!legal) return false;
        }
        while(legal) {
            int b=low(legal);
            legal&=legal-1;
            Bits u=used;
            Pos next=at;
            for(int i=0;i<9;i++) {
                int t=at[i], c=clockLaw==2?0:t-offset;
                while(t<tr->len[i]) {
                    int z=(*mask)[c++][tr->y[i][t++]];
                    if(z==b) break;
                    if(mode) u |= bits[(z+82-b)%82];
                }
                next[i]=t;
            }
            if(mode && weight(u)>36) continue;
            if(walkA(next,w+1,mode==2?u:0)) return true;
        }
        return false;
    }

    bool walkB(Pos at,int w,Bits used) {
        if(at==tr->len) return true;
        touch(w);
        uint8_t row[9][33],hit[9][82];
        Perm choices=id;
        int count=82;
        for(int i=8;i>=0;i--) {
            int left=tr->len[i]-at[i];
            if(left==0) continue;
            int len=min(33,left);
            fill_n(hit[i],82,len);
            for(int j=len-1;j>=0;j--) {
                int t=at[i]+j;
                int index=clockLaw==0?t:(clockLaw==1?t-w:j);
                int z=(*mask)[index][tr->y[i][t]];
                row[i][j]=z;
                hit[i][z]=j;
            }
            int next=0;
            for(int j=0;j<count;j++) {
                int b=choices[j], h=hit[i][b];
                if(h>=1 && h<=32) choices[next++]=b;
            }
            if(!(count=next)) return false;
        }
        while(count) {
            int b=choices[--count];
            Pos next=at;
            Bits u=used;
            for(int i=8;i>=0;i--) if(at[i]<tr->len[i]) {
                int n=hit[i][b];
                next[i]=min(tr->len[i],at[i]+n+1);
                // Name the space 81 instead of zero.
                if(mode) for(int j=0;j<n;j++)
                    u |= bits[(row[i][j]+81-b)%82];
            }
            if(mode && weight(u)>=37) continue;
            if(walkB(next,w+1,mode==2?u:0)) return true;
        }
        return false;
    }
};

struct Counts {
    long long total=0, caps=0, passes[3]={}, states[3]={}, atDepth[140]={};
    void print() {
        cout<<total<<' '<<caps;
        for(auto v:passes) cout<<' '<<v;
        for(auto v:states) cout<<' '<<v;
        for(auto v:atDepth) cout<<' '<<v;
        cout<<'\n';
    }
};
Counts stats[25];
int run(int arm, int trace, int absolute,int stride,int typ,int law,bool control=false) {
    Counts &st=stats[arm];
    tr=&traces[trace];
    clockLaw=law;
    ++st.total;
    unsigned sum=0;
    int result=0;
    try {
        for(mode=0;mode<(noGrammar?2:3);mode++) {
            Search s;
            s.remaining=LIMIT-sum;
            bool ok=noGrammar ? (replay?s.openB({},0,0):s.openA({},0,0))
                              : (replay?s.walkB({},0,0):s.walkA({},0,0));
            st.states[mode]+=s.expanded;
            sum+=s.expanded;
            if(sum>LIMIT) throw Cap{};
            if(!ok) {
                if(mode==0) st.atDepth[s.depth]++;
                break;
            }
            result++;
            st.passes[mode]++;
        }
    } catch(Cap&) {result=-1; ++st.caps;}
    if(result!=0 || control)
        cout<<"case "<<trace<<' '<<absolute<<' '<<stride<<' '<<typ<<' '<<law<<' '<<result<<'\n';
    return result;
}

int main(int argc,char **argv) {
    assert(argc==3 || argc==4);
    noGrammar=argc==4;
    replay=stoi(argv[1]);
    bool control=stoi(argv[2]);
    survey=argc==4 && string(argv[3])=="survey";
    setup();
    if(survey) {
        traces.resize(1);
        tr=&traces[0];
        Mask same;
        same.fill(id);
        mask=&same;
        mode=clockLaw=0;
        int nrows;
        while(cin>>nrows) {
            assert(nrows==9);
            Trace &query=traces[0];
            for(int i=0;i<9;i++) {
                cin>>query.len[i];
                assert(query.len[i]>=0 && query.len[i]<=136);
                for(int j=0;j<query.len[i];j++) {
                    int x; cin>>x; assert(x>=0 && x<82);
                    query.y[i][j]=x;
                }
            }
            Search search;
            int ans;
            try {
                ans=replay?search.openB({},0,0):search.openA({},0,0);
            } catch(Cap&) {ans=-1;}
            cout<<ans<<" "<<search.expanded<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
            if(clock()>1490.*CLOCKS_PER_SEC) return 2;
        }
        return 0;
    }
    int count;
    cin>>count;
    traces.resize(count);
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
        while(cin>>i>>s>>stride>>typ>>law) {
            compose(s,stride);
            mask=&masks[typ];
            uint64_t audit=0;
            for(int t=0;t<136;t++)
                for(int z:(*mask)[t]) audit=audit*257+z;
            cout<<"mask "<<audit<<'\n';
            run(0,i,s,stride,typ,law,true);
        }
    } else {
        Mask identity;
        identity.fill(id);
        mask=&identity;
        for(int i=0;i<count;i++) run(24,i,0,0,-1,0);
        for(int absolute=9;absolute<=LAST;absolute++) {
            if(clock()>1490.*CLOCKS_PER_SEC) {
                cout<<"cap "<<absolute<<endl;
                break;
            }
            for(int stride=81;stride<=82;stride++) {
                compose(absolute,stride);
                for(int typ=0;typ<4;typ++) {
                    mask=&masks[typ];
                    for(int i=0;i<count;i++) {
                        if(absolute<traces[i].lo || absolute>traces[i].hi) continue;
                        for(int law=0;law<3;law++)
                            run((stride-81)*12+3*typ+law,i,absolute,stride,typ,law);
                    }
                }
            }
            if(absolute%250==0 || absolute==LAST)
                cout<<"block "<<absolute<<' '<<double(clock())/CLOCKS_PER_SEC<<endl;
        }
    }
    for(auto &st:stats) {cout<<"summary "; st.print();}
    cout<<"cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
