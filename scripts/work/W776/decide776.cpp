// W776 decision: W700 shared-history (free count per coordinate-trie node) plus
// equal readers for panels A,B at raw c38..40. Primary = triple decomposition;
// optional checker = 2-D pair matrix (core776.hpp) with physically simulated slots.
// Usage: decide776 all A B [check] < payload           (every setting, like W724 rebuild)
//        decide776 one A B dr step lo id s [check] < payload   (one block; reports start s)
#ifndef W776_SEED
#define W776_SEED 234899046LL
#endif
#ifndef W776_TURNS
#define W776_TURNS 4484
#endif
#ifndef W776_NULL
#define W776_NULL 0
#endif
#define main w700_main_unused
#include "history.cpp"
#undef main
#include "core776.hpp"
#include <ctime>
#include <functional>
#include <cstring>

static double cpu(){ return double(clock())/CLOCKS_PER_SEC; }
static Record* R;
static int PA=6,PB=8;      // copied panels
static bool CHECK=false;
static const int SPAN=1024; // starts per window

// ---- slot trajectories -------------------------------------------------------
// Primary: slot of each coordinate at every turn boundary, then per-tick swaps.
struct Traj {
    int dir;
    vector<array<unsigned char,83>> atTurn; // atTurn[q][x] = slot of coordinate x at time 82q
    explicit Traj(int d):dir(d){
        array<unsigned char,83> slot; array<unsigned char,83> who;
        for(int x=0;x<83;x++){slot[x]=x;who[x]=x;}
        atTurn.push_back(slot);
        for(long t=0;t<long(ticks);t++){
            int k=dir==1?t%82:81-t%82, a=82-k, b=R->j[k];
            if(b){ int xa=who[a],xb=who[b]; swap(who[a],who[b]); slot[xa]=b; slot[xb]=a; }
            if(t%82==81) atTurn.push_back(slot);
        }
        for(int x=0;x<83;x++) assert(atTurn.back()[x]==x);
    }
    vector<unsigned char> path(int x,long W0,int n) const {
        vector<unsigned char> out(n);
        long q=W0/82; long t=q*82;
        int s=atTurn[q%turns][x];
        while(t<W0+n){
            if(t>=W0) out[t-W0]=s;
            int k=dir==1?t%82:81-t%82, a=82-k, b=R->j[k];
            if(b){ if(s==a) s=b; else if(s==b) s=a; }
            t++;
        }
        return out;
    }
};
// Checker: physical card array (cards = coordinates), every tick from time 0.
static vector<unsigned char> physicalPath(int dir,int x,long W0,int n){
    array<int,83> deck; for(int i=0;i<83;i++) deck[i]=i;
    vector<unsigned char> out(n);
    long T=W0+n;
    for(long t=0;t<T;t++){
        if(t>=W0){ int r=int(find(deck.begin(),deck.end(),x)-deck.begin()); out[t-W0]=r; }
        long tt=t%long(ticks);
        int k=dir==1?tt%82:81-tt%82, a=82-k, b=R->j[k];
        if(b) swap(deck[a],deck[b]);
    }
    return out;
}

// ---- trie with all node masks --------------------------------------------------
static void evalAll(const Tree& tr,const Blocks& b,vector<Mask>& nm){
    nm.assign(tr.nodes.size(),Mask());
    function<void(int)> go=[&](int p){
        auto& cur=tr.nodes[p];
        Mask m;
        for(int q:cur.children){
            go(q);
            if(m.empty()) m=nm[q];
            else for(int i=0;i<words;i++) m[i]&=nm[q][i];
        }
        if(p){
            if(m.empty()) m=b[cur.ask[0]];
            else reduce(m,b[cur.ask[0]]);
        }
        nm[p]=std::move(m);
    };
    go(0);
}
static inline bool gget(const Mask& m,long t){ t%=ticks; return (m[t>>6]>>(t&63))&1; }
static LB extract(const Mask& g,long W0,int n){
    LB out((n+63)/64,0);
    for(int i=0;i<n;i++) if(gget(g,W0+i)) lset(out,i);
    return out;
}
static LB onesLB(int n){ LB o((n+63)/64,~uint64_t(0)); if(n%64) o.back()=(uint64_t(1)<<(n%64))-1; return o; }

struct Setting { int dr,step,lo,id,f,h; array<char,83> bank; };
struct Paths { vector<int> pa,pb; int L; };

static Chain buildChain(const Tree& tr,const vector<Mask>& nm,const Blocks& b,const vector<int>& path,int L,int k40,
                        long W0,int n,bool physical,int dir,const Traj* traj){
    Chain C; C.m=k40-L;
    for(int j=0;j<C.m;j++){
        int node=path[L+1+j];
        C.good.push_back(extract(b[tr.nodes[node].ask[0]],W0,n));
        Mask acc; bool any=false;
        for(int q:tr.nodes[node].children){
            if(j<C.m-1 && q==path[L+2+j]) continue;
            if(!any){acc=nm[q];any=true;} else for(int i=0;i<words;i++) acc[i]&=nm[q][i];
        }
        LB lb=any?extract(acc,W0,n):onesLB(n);
        if(j<C.m-1) C.off.push_back(lb); else C.cont=lb;
    }
    for(int q=0;q<3;q++){
        int x=tr.nodes[path[k40-2+q]].ask[0];
        C.slot[q]=physical?physicalPath(dir,x,W0,n):traj->path(x,W0,n);
    }
    return C;
}

struct Stats776 { long blocks=0,shared=0,surv=0,checked=0,mismatch=0,triplesMax=0,replayOK=0,replayBad=0,witnesses=0; };

// Physical forward replay of a full witness (cards, direct swaps, search lookup).
struct Physical {
    int dir; vector<array<int,83>> pw; // pw[k]: slot map of 2^k full turns
    explicit Physical(int d):dir(d){
        array<int,83> one; for(int i=0;i<83;i++) one[i]=i;
        array<int,83> deck; for(int i=0;i<83;i++) deck[i]=i; // card i starts at slot i
        for(int t=0;t<82;t++){ int k=dir==1?t:81-t, a=82-k, b=R->j[k]; if(b) swap(deck[a],deck[b]); }
        for(int s=0;s<83;s++) one[deck[s]]=s; // card (=old slot) deck[s] now at slot s
        pw.push_back(one);
        for(int k=1;k<20;k++){ array<int,83> n2; for(int i=0;i<83;i++) n2[i]=pw.back()[pw.back()[i]]; pw.push_back(n2); }
    }
    void advance(array<int,83>& deck,long from,long cnt) const {
        for(long t=from;t<from+cnt;t++){ long tt=t%long(ticks); int k=dir==1?tt%82:81-tt%82, a=82-k, b=R->j[k]; if(b) swap(deck[a],deck[b]); }
    }
    void warm(array<int,83>& deck,long s) const {
        long q=s/82; array<int,83> d2=deck;
        for(int k=0;q;k++,q>>=1) if(q&1){ array<int,83> o; for(int i=0;i<83;i++) o[pw[k][i]]=d2[i]; d2=o; }
        deck=d2; advance(deck,(s/82)*82,s%82);
    }
};

#ifndef W776_NO_MAIN // (guard added after the Eye runs for diag776.cpp; no code change)
int main(int argc,char** argv){
    assert(argc>=4);
    string mode=argv[1]; PA=stoi(argv[2]); PB=stoi(argv[3]);
    Record rec; R=&rec;
    int oneDr=0,oneStep=0,oneLo=0,oneId=0; long oneS=-1; int ai=4;
    if(mode=="one"){ oneDr=stoi(argv[4]);oneStep=stoi(argv[5]);oneLo=stoi(argv[6]);oneId=stoi(argv[7]);oneS=stol(argv[8]); ai=9; }
    for(;ai<argc;ai++) if(string(argv[ai])=="check") CHECK=true;
    array<Packet,4> packets; vector<Tree> tries;
    for(int id=0;id<4;id++){
        for(int i=0;i<9;i++) packets[id][i]=coordinates(rec,rec.lines[i],1+2*(id/2),id%2,false);
        tries.emplace_back(packets[id],false);
    }
    Stats776 st; double t0=cpu();
    for(int dr:{1,-1}){
        if(mode=="one" && dr!=oneDr) continue;
        Phase phase(rec,dr);
        Traj traj(dr);
        Physical phys(dr);
        for(int step=1;step<=40;step++) for(int lo=1;lo<=82;lo++){
            if(mode=="one" && (step!=oneStep || lo!=oneLo)) continue;
            auto b=phase.membership(lo,37,step);
            for(int id=0;id<4;id++){
                if(mode=="one" && id!=oneId) continue;
                int f=1+2*(id/2),h=id%2;
                auto& pk=packets[id]; auto& tr=tries[id];
                if(mode=="all" && !independent(pk,b)) continue;
                auto root=tr.evaluate(b);
                if(root.empty()){ if(mode=="one") cout<<"one shared 0 start "<<0<<" survives 0\n"; continue; }
                vector<Mask> nm; evalAll(tr,b,nm);
                Mask R0=nm[0];
                for(int i=0;i<words;i++) assert(R0[i]==root[i]);
                Count nshared=0; for(int i=0;i<words;i++) nshared+=__builtin_popcountll(R0[i]&(i==words-1&&tail?endmask:~Word(0)));
                st.blocks++; st.shared+=nshared;
                Setting S{dr,step,lo,id,f,h,{}};
                for(int i=0;i<37;i++) S.bank[1+(lo-1+i*step)%82]=1;
                // paths
                auto walk=[&](int p){ vector<int> out; int q=0; for(int x:pk[p]){ int nx=-1; for(int c:tr.nodes[q].children) if(tr.nodes[c].ask[0]==x){nx=c;break;} assert(nx>=0); out.push_back(nx); q=nx; } return out; };
                auto pa=walk(PA),pb=walk(PB);
                int L=-1; while(L+1<int(min(pa.size(),pb.size())) && pa[L+1]==pb[L+1]) L++;
                int k40=40-f;
                assert(L+3<=k40 && int(pa.size())>k40 && int(pb.size())>k40);
                // windows of starts
                vector<long> starts; for(long t=0;t<long(ticks);t++) if(gget(R0,t)) starts.push_back(t);
                Mask U(words+2,0);
                long mism=0,tmax=0;
                for(size_t c0=0;c0<starts.size();){
                    size_t c1=c0; while(c1+1<starts.size() && starts[c1+1]-starts[c0]<SPAN) c1++;
                    long A0=starts[c0],B0=starts[c1];
                    long W0=A0; int n=int(B0-A0)+41*82+1;
                    Chain CA=buildChain(tr,nm,b,pa,L,k40,W0,n,false,dr,&traj);
                    Chain CB=buildChain(tr,nm,b,pb,L,k40,W0,n,false,dr,&traj);
                    long ntr=0; LB u=coupledU(CA,CB,n,S.bank,&ntr); tmax=max(tmax,ntr);
                    long valid=B0+long(L+1)*82-W0; // u in [0,valid] exact
                    if(CHECK){
                        Chain XA=buildChain(tr,nm,b,pa,L,k40,W0,n,true,dr,nullptr);
                        Chain XB=buildChain(tr,nm,b,pb,L,k40,W0,n,true,dr,nullptr);
                        for(int q=0;q<3;q++){ assert(XA.slot[q]==CA.slot[q]); assert(XB.slot[q]==CB.slot[q]); }
                        LB v=coupled2D(XA,XB,n,S.bank);
                        for(long i=0;i<=valid;i++) if(lget(u,i)!=lget(v,i)) mism++;
                        st.checked++;
                    }
                    for(long i=0;i<=valid;i++) if(lget(u,i)){ long t=(W0+i)%ticks; U[t>>6]|=Word(1)<<(t&63); }
                    c0=c1+1;
                }
                st.mismatch+=mism; st.triplesMax=max(st.triplesMax,tmax);
                // upward from L to root
                vector<Mask> adj(max(L+1,0));
                Mask m=U;
                auto andOthers=[&](Mask& mm,int node,int skip1,int skip2){
                    for(int q:tr.nodes[node].children) if(q!=skip1 && q!=skip2) for(int i=0;i<words;i++) mm[i]&=nm[q][i];
                };
                if(L>=0){
                    andOthers(m,pa[L],pa[L+1],pb[L+1]);
                    reduce(m,b[tr.nodes[pa[L]].ask[0]]); adj[L]=m;
                    for(int d=L-1;d>=0;d--){ andOthers(m,pa[d],pa[d+1],-1); reduce(m,b[tr.nodes[pa[d]].ask[0]]); adj[d]=m; }
                    andOthers(m,0,pa[0],-1);
                }else andOthers(m,0,pa[0],pb[0]);
                vector<long> surv;
                for(long t=0;t<long(ticks);t++) if(gget(m,t)){ assert(gget(R0,t)); surv.push_back(t); }
                st.surv+=surv.size();
                // witnesses: assign every node a time, then physical replay
                long ok=0,bad=0;
                for(size_t wi=0;wi<surv.size();wi++){
                    long s=surv[wi];
                    vector<long> T(tr.nodes.size(),-1);
                    bool fail=false;
                    function<void(int,long)> assign=[&](int node,long t){
                        T[node]=t;
                        auto& ch=tr.nodes[node].children;
                        if(ch.empty()) return;
                        // which constraint applies to the common child time?
                        int dA=-1; for(int d=0;d<=L;d++) if(pa[d]==node) dA=d;
                        bool isRoot=node==0;
                        bool onPath=isRoot||dA>=0;
                        int depth=isRoot?-1:dA; // depth of node on pa (-1: root or off path)
                        long u=-1;
                        if(isRoot){
                            u=t; // first requests at the start time
                        }else{
                            for(int c=0;c<=82 && u<0;c++){
                                long tt=t+c; bool good=true;
                                for(int q:ch){
                                    const Mask* mk=&nm[q];
                                    if(depth>=0 && depth<L && q==pa[depth+1]) mk=&adj[depth+1];
                                    if(onPath && depth==L && L>=0 && (q==pa[L+1]||q==pb[L+1])) mk=&U;
                                    if(!gget(*mk,tt)){good=false;break;}
                                }
                                if(good) u=tt;
                            }
                        }
                        if(u<0){fail=true;return;}
                        bool chainParent=onPath && depth==L; // children include both chains (L=-1: root)
                        for(int q:ch){
                            if(chainParent && (q==pa[L+1]||q==pb[L+1])) continue;
                            assign(q,u);
                        }
                        if(chainParent){
                            int m2=k40-L; long W0=u; int n=m2*82+200;
                            Chain CA=buildChain(tr,nm,b,pa,L,k40,W0,n,false,dr,&traj);
                            Chain CB=buildChain(tr,nm,b,pb,L,k40,W0,n,false,dr,&traj);
                            Triples TA=triples(CA,n,S.bank),TB=triples(CB,n,S.bank);
                            bool found=false;
                            for(auto& [k,ma]:TA.a38){
                                auto it=TB.a38.find(k); if(it==TB.a38.end()) continue;
                                vector<LB> la,lb2;
                                LB ua=backChain(CA,ma,&la),ub=backChain(CB,it->second,&lb2);
                                if(!(lget(ua,0)&&lget(ub,0))) continue;
                                int r39=(k/83)%83,r40=k%83;
                                la[m2-2]=TA.a39[{r39,r40}]; la[m2-1]=TA.a40[r40];
                                lb2[m2-2]=TB.a39[{r39,r40}]; lb2[m2-1]=TB.a40[r40];
                                for(int side=0;side<2 && !fail;side++){
                                    auto& C=side?CB:CA; auto& lv=side?lb2:la; auto& p=side?pb:pa;
                                    long tt=0; // local
                                    T[p[L+1]]=W0;
                                    for(int j=0;j<m2-1 && !fail;j++){
                                        long nt=-1;
                                        for(int c=0;c<=82;c++) if(tt+c<n && lget(lv[j+1],tt+c) && lget(C.off[j],tt+c)){nt=tt+c;break;}
                                        if(nt<0){fail=true;break;}
                                        // siblings of the chain child take the same time
                                        for(int q:tr.nodes[p[L+1+j]].children) if(q!=p[L+2+j]) assign(q,W0+nt);
                                        tt=nt; T[p[L+2+j]]=W0+tt;
                                    }
                                    // below the last copy level: ordinary subtree
                                    if(!fail) assign(p[k40],W0+tt);
                                }
                                found=true; break;
                            }
                            if(!found) fail=true;
                        }
                    };
                    assign(0,s);
                    // physical replay
                    bool good=!fail;
                    vector<vector<int>> readers(9);
                    vector<vector<long>> adv(9);
                    for(int i=0;i<9 && good;i++){
                        auto& w=rec.lines[i];
                        array<int,83> deck; for(int z=0;z<83;z++) deck[z]=rec.deck[z];
                        if(h){ int z=int(find(deck.begin(),deck.end(),w[f-1])-deck.begin()); swap(deck[0],deck[z]); }
                        phys.warm(deck,s);
                        long time=s;
                        // the trie path of panel i
                        int q=0;
                        for(int j=f;j<int(w.size());j++){
                            int nx=-1; for(int c:tr.nodes[q].children) if(tr.nodes[c].ask[0]==pk[i][j-f]){nx=c;break;}
                            q=nx;
                            if(T[q]!=time){good=false;break;}
                            int r=int(find(deck.begin(),deck.end(),w[j])-deck.begin());
                            if(r>=83 || !S.bank[r]){good=false;break;}
                            readers[i].push_back(r);
                            swap(deck[0],deck[r]);
                            if(j+1<int(w.size())){
                                int nq=-1; for(int c:tr.nodes[q].children) if(tr.nodes[c].ask[0]==pk[i][j+1-f]){nq=c;break;}
                                long cnt=T[nq]-T[q];
                                if(cnt<0||cnt>82){good=false;break;}
                                adv[i].push_back(cnt);
                                phys.advance(deck,time,cnt); time+=cnt;
                            }
                        }
                    }
                    if(good) for(int raw=38;raw<=40;raw++) if(readers[PA][raw-f]!=readers[PB][raw-f]) good=false;
                    if(good) ok++; else bad++;
                    if(good && wi==0){
                        // one witness per block to the independent Python replay (stdout pipe only)
                        cout<<"WIT "<<dr<<' '<<step<<' '<<lo<<' '<<id<<' '<<s;
                        for(int i=0;i<9;i++){ cout<<" |"; for(long a:adv[i]) cout<<' '<<a; }
                        cout<<'\n';
                        st.witnesses++;
                    }
                }
                st.replayOK+=ok; st.replayBad+=bad;
                cout<<"block "<<dr<<' '<<step<<' '<<lo<<' '<<id<<" L "<<L<<" shared "<<nshared<<" surv "<<surv.size()
                    <<" triplesmax "<<tmax<<" mismatch "<<mism<<" replay "<<ok<<' '<<bad<<'\n';
                if(mode=="one"){
                    bool inS=gget(R0,oneS),inU=find(surv.begin(),surv.end(),oneS)!=surv.end();
                    cout<<"one shared "<<inS<<" survives "<<inU<<'\n';
                }
                cout.flush();
            }
        }
        cerr<<"dir "<<dr<<" done cpu "<<cpu()-t0<<endl;
    }
    cout<<"total blocks "<<st.blocks<<" shared "<<st.shared<<" surv "<<st.surv<<" checkedwindows "<<st.checked
        <<" mismatch "<<st.mismatch<<" replayok "<<st.replayOK<<" replaybad "<<st.replayBad<<" triplesmax "<<st.triplesMax
        <<" cpu "<<cpu()-t0<<endl;
}
#endif
