// Follow-up 4: chronological marginal reachability through possible spaces.
// No cache or assumed equality between panels. Both checks are monotone in S.
#define W708_LIBRARY
#include "support.cpp"
struct Event{int k,x,t,idx;};
struct Reach:Proof {
    vector<Event> events;
    B bad[83],phys_bad[83];
    I probes=0, fallback=0;
    Reach(const Problem &p,int d,int h):Proof(p,d,h){
        for(int i=0;i<n;i++){
            int next=(i+d)%n;
            phys_bad[i]=(i==h ? 0 : one((i+n-d)%n))|(next==h?0:one(next));
            bad[i]=(i?one(i-1):0)|(i+1==n?0:one(i+1));
        }
        for(int t=0;;t++){
            auto old=events.size();
            for(int k=0;k<p.m;k++) if(t<int(q[k].size())){
                assert(t<140);
                events.push_back({k,q[k][t],t%n,t});
            }
            if(old==events.size()) break;
        }
    }
    bool fail(B S,int clocks=140){
        ++probes;
        B forbid=one(1);
        B changes[9][140];
        int length[9]={};
        for(auto e:events){
            if(e.idx>=clocks) break;
            B r=one(e.x);
            for(int i=0;i<length[e.k];i++){
                B patch=changes[e.k][i];
                if(r&patch) r|=patch;
            }
            r=clockwise(r,n-e.t,n)&~forbid;
            if(!r) return true;
            if(!(r&(r-1))) forbid|=bad[first(r)];
            if(r&1) changes[e.k][length[e.k]++]=clockwise(S,e.t+1,n);
        }
        return false;
    }
    // Independent check in physical slots at the current clock. Translate each
    // earlier patch by the number of advances SINCE that move. Track the bank
    // and both directed edge tests explicitly when forming the forbidden set.
    bool replay(B S) const {
        B patch=0;
        for(B b=S;b;b&=b-1) patch|=one(slot[first(b)]);
        int past[9][140],len[9]={};
        B blocked=phys_bad[h];
        for(auto e:events){
            int x=(p.y[e.k][e.idx]+n-(e.idx*d)%n)%n;
            B r=one(x);
            for(int i=0;i<len[e.k];i++){
                int dist=(e.idx-past[e.k][i])*d%n;
                B moved=((patch>>dist)|(patch<<(n-dist)))&all;
                if(r&moved) r|=moved;
            }
            r&=~blocked;
            if(!r) return true;
            if(r&one(h)) past[e.k][len[e.k]++]=e.idx+1;
            if(count_bits(r)==1) blocked|=phys_bad[first(r)];
        }
        return false;
    }
    // Heuristic only. The first conflicting clean pair suggests a short clause.
    // The branch actually used must pass a fresh replay at its maximal support.
    B hint(B chosen,B out){
        B used=1,why[83];why[0]=0;
        B U[9]={},past[9]={},H[9]={};
        for(auto e:events){
            int k=e.k,t=e.t,x=e.x,v=(x+n-t)%n;
            bool clean=!(U[k]&one(x));
            if(clean && !(used&one(v))){
                B neighbors=(one(v-1)|one(v+1))&used;
                B req=(H[k]|clockwise(past[k],x,n))&~out;
                if(neighbors) return req|why[first(neighbors)];
                used|=one(v);
                why[v]=req;
            }
            if(v==0 || (!clean && (U[k]&one(t)))){
                U[k]|=clockwise(chosen,t+1,n);
                past[k]|=one(n-t-1);
            }else if(past[k]){
                B a=clockwise(past[k],x,n)&~(out|H[k]);
                B b=clockwise(past[k],t,n)&~(out|H[k]);
                H[k]|=!clean ? b : ((U[k]&one(t)) || count_bits(a)<=count_bits(b) ? a : b);
            }
        }
        ++fallback;
        return all&~(chosen|out);
    }
    // Extend a known failing support in chunks to shrink the branch disjunction.
    void enlarge(B &base,B extra){
        if(!extra) return;
        if(fail(base|extra,heuristic_clocks)){base|=extra;return;}
        if(!(extra&(extra-1))) return;
        B part=extra;
        for(int i=count_bits(extra)/2;i>0;i--) part&=part-1;
        enlarge(base,part);enlarge(base,extra^part);
    }
    int heuristic_clocks=140;
    bool solve(B chosen,B out,int left){
        if(nodes==cap){limited=true;return false;}
        ++nodes;
        if(!fail(chosen)){assert(!replay(chosen));return false;}
        B largest=chosen;
        if(left){
            B possible=all&~out;
            if(fail(possible,chosen ? heuristic_clocks : 140)) largest=possible;
            else{
                B H=hint(chosen,out);
                assert(!(H&(chosen|out)));
                largest=possible&~H;
                assert(fail(largest));
                enlarge(largest,H);
            }
        }
        assert(replay(largest));++verified;
        if(!left){++terminal;return true;}
        B choice=all&~(out|largest);
        if(!choice){++pruned;return true;}
        ++splits;
        while(choice){
            B b=choice&-choice;
            if(!solve(chosen|b,out,left-1)) return false;
            out|=b;choice^=b;
        }
        return true;
    }
    int arc_limit(int start){
        int l=0,r=n+1;
        // A length-zero support may survive on controls.
        if(!fail(0)){assert(!replay(0));return -1;}
        auto mask=[&](int size){
            B s=0;
            for(int j=0;j<size;j++) s|=one(relative[(start+j)%n]);
            return s;
        };
        while(l+1<r){
            int mid=(l+r)/2;
            if(fail(mask(mid))) l=mid; else r=mid;
        }
        assert(replay(mask(l)));
        if(r<=n) assert(!replay(mask(r)));
        return l;
    }
};
#ifndef W708_REACH_LIBRARY
int main(int argc,char **argv){
    assert(argc==2);
    string mode=argv[1],name;
    int f,k,d,h;
    while(cin>>name>>f>>k){
        Problem p;p.read();
        if(mode=="test"){
            cin>>d>>h;
            Reach a(p,d,h);
#ifdef W708_OPENING
            a.heuristic_clocks=7;
#endif
            if(p.n==83){
                B planted=0;
                for(int j=0,v;j<k;j++){cin>>v; planted|=one(a.relative[v]);}
                assert(count_bits(planted)==k);
                assert(!a.fail(planted) && !a.replay(planted));
                cout<<"0 0 0 0\n";
                continue;
            }
            int truth=a.solve(0,0,k),b=1;
            I strict=0;
            for(B s=0;s<one(p.n);s++){
                bool v=a.fail(s);
                assert(v==a.replay(s));
                if(count_bits(s)<=k) b&=v;
                strict+=v && !a.physical(s);
                if(v && s) assert(a.fail(s&(s-1)));
            }
            for(int i=0;i<p.n;i++){
                B s=0;int last=-1;
                for(int j=0;j<=p.n;j++){
                    if(a.fail(s)) last=j;
                    s|=one(a.relative[(i+j)%p.n]);
                }
                assert(last==a.arc_limit(i));
            }
            assert(b==truth && !a.limited);
            cout<<truth<<' '<<a.nodes<<' '<<a.verified<<' '<<strict<<'\n';
        }else{
            auto t0=chrono::steady_clock::now();
            I nodes=0,terminal=0,pruned=0,split=0,verified=0,probes=0,fallback=0;
            int bases=0;
            vector<I> limits(p.n+2);
            string state="zero";
            for(d=1;d<p.n && state=="zero";d++) for(h=0;h<p.n;h++){
                Reach a(p,d,h);
#ifdef W708_OPENING
                a.heuristic_clocks=7;
                for(auto &row:p.y) assert(int(row.size())==25-f);
#endif
                if(k==0){
                    if(a.fail(a.all)){
                        assert(a.replay(a.all));
                        limits[p.n+1]+=p.n;
                    }else for(int i=0;i<p.n;i++) limits[a.arc_limit(i)+1]++;
                    probes+=a.probes;
                    continue;
                }
                a.cap-=nodes;
                bool done=a.solve(0,0,k);
                nodes+=a.nodes; terminal+=a.terminal;pruned+=a.pruned;split+=a.splits;
                verified+=a.verified;probes+=a.probes;fallback+=a.fallback;
                if(!done){state=a.limited?"cap":"relaxed";break;}
                bases++;
            }
            double seconds=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
            cout<<name<<' '<<f<<' '<<k<<' '<<seconds<<' '<<probes;
            if(k==0){
                for(auto x:limits) cout<<' '<<x;
            }else cout<<' '<<state<<' '<<bases<<' '<<nodes<<' '<<terminal<<' '
                 <<pruned<<' '<<split<<' '<<verified<<' '<<fallback;
            cout<<endl;
        }
    }
}
#endif
