// W708 follow-up 5. Domains are supersets. Independent physical replay
// composes relations only between successive sightings of the same card.
#define W708_REACH_LIBRARY
#include "reach.cpp"
using Domains=vector<vector<B>>;
bool spaced=false;
struct Chain{
    const Reach &a;
    const Problem &p;
    const int n,d,h;
    const B all,patch;
    B shifted[140],zero[140];
    bool verify;
    int forks=0,cap=2000;
    I sweeps=0;
    Chain(const Reach &r,B physical_patch,bool verifier):
        a(r),p(a.p),n(a.n),d(a.d),h(a.h),all(a.all),patch(physical_patch),verify(verifier){
        B mask=0;
        for(int i=0;i<n;i++) if(patch&one(i)) mask|=one(a.relative[i]);
        for(int t=0;t<140;t++){
            shifted[t]=clockwise(mask,(t+1)%n,n);
            zero[t]=verify?one(h):one(t%n);
        }
    }
    bool changed=false;
    bool intersect(B &x,B y){
        B old=x;x&=y;changed|=x!=old;return x!=0;
    }
    // Sweep all card domains in reset coordinates. Apply both directions
    // of the event relation; its diagonal includes the choice not to move.
    bool sweep(Domains &x){
        B bad=one(1);
        for(int k=0;k<p.m;k++) for(int t=0;t<int(x[k].size());t++){
            B v=x[k][t];
            if(spaced && v==zero[t]){
                if(t && !intersect(x[k][t-1],~zero[t-1])) return false;
                if(t+1<int(x[k].size()) && !intersect(x[k][t+1],~zero[t+1])) return false;
            }
            if(!(v&(v-1))) bad|=a.bad[(first(v)+n-t%n)%n];
        }
        for(int k=0;k<p.m;k++){
            B possible[83];
            const auto &orig=a.q[k];
            for(int dir:{1,-1}){
                for(int i=0;i<n;i++) possible[i]=dir==1?one(i):all;
                int m=x[k].size();
                for(int i=0;i<m;i++){
                    int t=dir==1?i:m-1-i, c=orig[t];
                    B &read=x[k][t],area=shifted[t],space=zero[t];
                    if(!intersect(read,clockwise(all^bad,t%n,n))) return false;
                    if(dir==1 && !intersect(read,possible[c])) return false;
                    if(read&space){
                        for(int j=0;j<n;j++)
                            if(j!=c && (possible[j]&area)) possible[j]|=area;
                    }
                    if(dir==1){
                        possible[c]=read;
                        if(read&space&area) possible[c]|=area;
                    }else{
                        B before=possible[c];
                        if(before&area) before|=space&area;
                        if(!intersect(read,before)) return false;
                        possible[c]=read;
                    }
                }
            }
        }
        return true;
    }
    B rotate_left(B r,int t) const {
        int z=t*d%n;
        return ((r>>z)|(r<<(n-z)))&all;
    }
    // Domains are physical slots at the observation. Work along chains
    // from reset to first occurrence and between consecutive occurrences.
    // gap(u,t) contains no emission of this card. Relative rotations are
    // evaluated at t, independently of the sweep's step-ordered masks.
    bool edges(Domains &x){
        B allowed=all;
        for(auto &row:x) for(B r:row) if(count_bits(r)==1){
            int v=first(r);
            if(v!=h) allowed&=~one((v+n-d)%n);
            if((v+d)%n!=h) allowed&=~one((v+d)%n);
        }
        for(int k=0;k<p.m;k++){
            auto &row=x[k];
            int last[83];fill(last,last+n,-1);
            for(int t=0;t<int(row.size());t++){
                if(spaced && ((t>0 && row[t-1]==one(h)) ||
                   (t+1<int(row.size()) && row[t+1]==one(h))))
                    if(!intersect(row[t],all^one(h))) return false;
                int c=p.y[k][t],u=last[c];
                last[c]=t;
                B fwd=u<0?rotate_left(one(c),t):rotate_left(row[u],t-u);
                B from_h=u<0?0:rotate_left(one(h),t-u);
                for(int j=max(u,0);j<t;j++) if(row[j]&one(h)){
                    B region=rotate_left(patch,t-j-1);
                    if(fwd&region&(j==u?from_h:all)) fwd|=region;
                }
                if(!intersect(row[t],fwd&allowed)) return false;
                if(u<0) continue;
                B back=row[t];
                for(int j=t-1;j>=u;j--) if(row[j]&one(h)){
                    B region=rotate_left(patch,t-j-1);
                    if(back&region) back|=region&(j==u?from_h:all);
                }
                if(!intersect(row[u],rotate_left(back,n-(t-u)%n))) return false;
            }
        }
        return true;
    }
    int solve(Domains &x){
        do{
            changed=false;
            ++sweeps;
            if(verify?!edges(x):!sweep(x)) return 0;
        }while(changed);
        int k0=-1,t0=10000;
        for(int k=0;k<p.m;k++) for(int t=0;t<int(x[k].size())&&t<t0;t++)
            if((x[k][t]&zero[t]) && (x[k][t]&~zero[t])){k0=k;t0=t;break;}
        if(k0<0) return 1;
        if(forks==cap) return 2;
        ++forks;
        Domains other=x;
        other[k0][t0]=zero[t0];
        x[k0][t0]&=~zero[t0];
        int ret=solve(other);
        return ret?ret:solve(x);
    }
    int run(){
        Domains x;
        for(auto &row:p.y) x.emplace_back(row.size(),all);
        return solve(x);
    }
};
struct Tally{
    int n=0,closed=0,open=0,caps=0,disagree=0;
    I forks[2]={},passes[2]={};
    void test(Reach &a,B patch,I *remaining){
        int truth[2];
        for(int j=0;j<2;j++){
            Chain c(a,patch,j);
            c.cap=min<I>(c.cap,remaining[j]);
            truth[j]=c.run();forks[j]+=c.forks;passes[j]+=c.sweeps;
            remaining[j]-=c.forks;
        }
        n++;
        if(truth[0]==2||truth[1]==2) caps++;
        else if(truth[0]!=truth[1]) disagree++;
        else if(truth[0]==0) closed++;
        else open++;
    }
};
struct Arm {int d,h,start;};
int main(int argc,char **argv){
    assert(argc==2 || argc==3);
    spaced=argc==3;
    string mode=argv[1],deck;
    int f;
    auto begin=chrono::steady_clock::now();
    while(cin>>deck>>f){
        Problem p;p.read();
        int proved=0;
        if(spaced && mode!="test") cin>>proved;
        I remaining[]={20000000,20000000};
        if(mode=="test"){
            int d,h;cin>>d>>h;
            B S=0;
            for(int i=0,v;i<p.n;i++){cin>>v;if(v) S|=one(i);}
            Reach a(p,d,h);
            if(p.n==83){
                Domains readings;
                for(auto &row:p.y){
                    readings.emplace_back();
                    for(size_t i=0;i<row.size();i++){
                        int v;cin>>v;
                        readings.back().push_back(one(v));
                    }
                }
                for(int j=0;j<2;j++){
                    Chain c(a,S,j); Domains copy=readings;
                    if(!j) for(auto &row:copy) for(int t=0;t<int(row.size());t++)
                        row[t]=one((a.relative[first(row[t])]+t)%83);
                    assert(c.solve(copy)==1 && !c.forks);
                }
                cout<<"0 0 0\n";
                continue;
            }
            Tally t;t.test(a,S,remaining);
            assert(!t.disagree && !t.caps);
            cout<<t.closed<<' '<<t.forks[0]<<' '<<t.forks[1]<<'\n';
            continue;
        }
        auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-begin).count();};
        double start=elapsed();
        vector<Arm> by_length[42];
        // Recreate each interval crossing using the chronological condition.
        for(int d=1;d<83;d++) for(int h=0;h<83;h++){
            Reach a(p,d,h);
            if(a.fail(a.all)){assert(a.replay(a.all));continue;}
            for(int s=0;s<83;s++){
                int l=a.arc_limit(s)+1;
                if(l<=41) by_length[l].push_back({d,h,s});
            }
        }
        vector<Arm> active;
        for(int len=1;len<=41;len++){
            active.insert(active.end(),by_length[len].begin(),by_length[len].end());
            if(len<=proved) continue;
            if(active.empty()) continue;
            Tally t;
            for(auto arm:active){
                if(elapsed()>=900 || !remaining[0] || !remaining[1]) break;
                Reach a(p,arm.d,arm.h);
                B patch=clockwise(one(len)-1,arm.start,83);
                t.test(a,patch,remaining);
                if(t.caps||t.open||t.disagree) break;
            }
            cout<<deck<<" "<<f<<" "<<len<<" "<<active.size()<<" "<<t.n<<" "<<t.closed<<" "
                <<t.open<<" "<<t.caps<<" "<<t.disagree<<" "<<t.forks[0]<<" "<<t.forks[1]<<" "
                <<t.passes[0]<<" "<<t.passes[1]<<" "<<elapsed()-start<<endl;
            if(t.closed!=int(active.size())) break;
        }
        cerr<<deck<<" c"<<f<<" "<<elapsed()-start<<" s, used "<<20000000-remaining[0]<<" / "<<20000000-remaining[1]<<endl;
        if(elapsed()>=900) break;
    }
}
