#define W801_CLOCK_ONLY
#include "phase.cpp"
using Word=uint64_t;
constexpr int Kmax=16,W=(N*(N-1)/2+63)/64;
U ways[H+1][Kmax+1];
struct Set {
    array<Word,W> data;
    void remove(int p){data[p/64]&=~(1ULL<<(p%64));}
    bool bit(int p)const{return data[p/64]>>(p%64)&1;}
    int size()const{int s=0;for(auto u:data)s+=__builtin_popcountll(u);return s;}
    Set operator &(const Set &v)const{
        Set r;
        for(int i=0;i<W;i++)r.data[i]=data[i]&v.data[i];
        return r;
    }
    void add(const Set& x){for(int i=0;i<W;i++)data[i]|=x.data[i];}
};
string digits(U n){
    if(n<10)return string(1,char('0'+n));
    return digits(n/10)+char('0'+n%10);
}
struct Counter {
    long long nodes=0;
    U rejected=0,passed=0;
    double deadline;
    void enter(){
        ++nodes;
        if(nodes>5000000 || (nodes%4096==0 && now()>deadline))throw 1;
    }
};
using Table=vector<vector<Set>>;
bool support_check=false;
struct Packet {
    int n,h,k,stop,d,threshold;
    Matrix z;
    Set all;
    Packet(int N0,int H0,int K0,int S,int D,int m,int cut):
        n(N0),h(H0),k(K0),stop(S),d(D),threshold(cut),z(m),all{}{
        assert(0<h && h<=H && n<=N && 0<k && k<=Kmax);
        for(int i=0;i<n*(n-1)/2;i++)all.data[i/64]|=1ULL<<(i%64);
        for(auto& row:z){
            int length;cin>>length;
            assert(length<=h);
            row.resize(length);
            for(int &y:row){cin>>y;assert(y<n && y>=0);}
        }
    }
    bool impossible(const Set& x,bool second) const {
        int edges=x.size();
        if(edges<threshold)return true;
        if(!support_check || edges>128)return false;
        U used=0;
        if(!second){
            static array<U,N*(N-1)/2> codes=[](){
                array<U,N*(N-1)/2> a{};
                for(int y=1;y<N;y++)for(int x=0;x<y;x++)
                    a[y*(y-1)/2+x]=(one<<y)|(one<<x);
                return a;
            }();
            for(int j=0;j<W;j++)for(Word u=x.data[j];u;u&=u-1)
                used|=codes[64*j+__builtin_ctzll(u)];
        }else{
            for(int y=1;y<n;y++){
                int start=y*(y-1)/2;
                int a=start/64,shift=start%64;
                U z=x.data[a]>>shift;
                if(shift+y>64)z|=U(x.data[a+1])<<(64-shift);
                if(shift+y>128)z|=U(x.data[a+2])<<(128-shift);
                z&=(one<<y)-1;
                if(z)used|=z|(one<<y);
            }
        }
        return countBits(used)<threshold+1;
    }
    Table direct(const Clock& c){
        Table a(h,vector<Set>(k+1,all));
        for(auto& row:z){
            vector<int> time(n,-1);
            for(int t=0;t<int(row.size());t++){
                int y=row[t];
                for(int x=0;x<n;x++)if(x!=y && time[x]<=time[y]){
                    int u=max(x,y),v=min(x,y);
                    int idx=u*(u-1)/2+v;
                    for(int i=0;i<=k;i++)if(!(c.m[d][stop+81*t+i][y]>>x&1))
                        a[t][i].remove(idx);
                }
                time[y]=t;
            }
        }
        return a;
    }
    Table projected(const Clock& c){
        Table a(h,vector<Set>(k+1,all));
        int idx=0;
        for(int y=1;y<n;y++)for(int x=0;x<y;x++,idx++){
            for(const auto& row:z){
                int previous=-1;
                for(int t=0;t<int(row.size());t++){
                    int v=row[t];
                    if(v!=x && v!=y)continue;
                    if(previous<0 || previous==v){
                        int other=x+y-v;
                        for(int i=k;i>=0;i--)
                            if(c.m[d][stop+81*t+i][v]>>other&1)a[t][i].remove(idx);
                    }
                    previous=v;
                }
            }
        }
        return a;
    }
    // Assign the first remaining delay. Suffix[t][a] permits any
    // continuation starting at a or higher, independently per pair.
    void forward(const Table &row,Counter& out){
        Table suffix(h+1,vector<Set>(k+1,all));
        for(int t=h-1;t>=0;t--)for(int a=k;a>=0;a--){
            suffix[t][a]=row[t][a]&suffix[t+1][a];
            if(a<k)suffix[t][a].add(suffix[t][a+1]);
        }
        auto visit=[&](auto&& self,int t,int a,const Set& live)->void{
            out.enter();
            if(live.size()<threshold){out.rejected+=ways[h-t][k-a];return;}
            if(t==h || a==k){out.passed++;return;}
            for(int v=a;v<=k;v++)
                self(self,t+1,v,live&row[t][v]&suffix[t+1][v]);
        };
        visit(visit,0,0,suffix[0][0]);
    }
    // A second version of the first proof. Precompute segments by
    // reverse DP, and assign pivots in decreasing order of interval length.
    void intervals(const Table& row,Counter& out){
        struct Gap {int s,e,lo,hi;};
        auto split=[](int s,int e){return s+(e-s)*2/5;};
        vector<Set> cache(h*(k+1)*(k+1));
        auto bound=[&](Gap r)->const Set&{
            if(r.e==r.s)return all;
            return cache[(split(r.s,r.e)*(k+1)+r.lo)*(k+1)+r.hi];
        };
        auto init=[&](auto&& self,int s,int e)->void{
            if(s==e)return;
            int t=split(s,e);
            for(int hi=0;hi<=k;hi++){
                array<Set,Kmax+1> ok;
                ok.fill(all);
                for(int u=e-1;u>=s;u--){
                    Set running{};
                    for(int v=hi;v>=0;--v){
                        running.add(ok[v]&row[u][v]);
                        ok[v]=running;
                    }
                }
                for(int lo=0;lo<=hi;lo++)cache[(t*(k+1)+lo)*(k+1)+hi]=ok[lo];
            }
            self(self,s,t);self(self,t+1,e);
        };
        init(init,0,h);
        auto visit=[&](auto&& self,vector<Gap>& parts,const Set& possible)->void{
            out.enter();
            if(impossible(possible,false)){
                U times=1;
                for(Gap r:parts)times*=ways[r.e-r.s][r.hi-r.lo];
                out.rejected+=times;
                return;
            }
            if(parts.empty()){out.passed++;return;}
            int pivot=0;
            for(int u=1;u<int(parts.size());u++)
                if(parts[u].e-parts[u].s>parts[pivot].e-parts[pivot].s)pivot=u;
            Gap r=parts[pivot];
            parts.erase(parts.begin()+pivot);
            int t=split(r.s,r.e);
            for(int i=r.hi;i>=r.lo;i--){
                Gap left{r.s,t,r.lo,i},right{t+1,r.e,i,r.hi};
                auto depth=parts.size();
                if(right.e>right.s && right.hi>right.lo)parts.push_back(right);
                if(left.e>left.s && left.hi>left.lo)parts.push_back(left);
                Set next=possible&row[t][i]&bound(right)&bound(left);
                self(self,parts,next);
                parts.resize(depth);
            }
            parts.insert(parts.begin()+pivot,r);
        };
        vector<Gap> parts{{0,h,0,k}};
        parts.reserve(k+2);
        visit(visit,parts,bound(parts.front()));
    }
    // An interval stores all locally possible pairs per delay bracket.
    // The pinned middle value is shared by the left and right brackets.
    void middle(const Table &row,Counter& out){
        struct Seg{int l,r,a,b;};
        vector<Set> store(h*(k+1)*(k+1));
        auto get=[&](Seg s)->const Set&{
            if(s.l==s.r)return all;
            int idx=(((s.l+s.r)/2)*(k+1)+s.a)*(k+1)+s.b;
            return store[idx];
        };
        auto prepare=[&](auto&& self,int l,int r)->void{
            if(l==r)return;
            int mid=(l+r)/2;
            self(self,l,mid);self(self,mid+1,r);
            for(int a=0;a<=k;a++)for(int b=a;b<=k;b++){
                Set combined{};
                for(int v=a;v<=b;v++)
                    combined.add(get({l,mid,a,v})&row[mid][v]&get({mid+1,r,v,b}));
                store[(mid*(k+1)+a)*(k+1)+b]=combined;
            }
        };
        prepare(prepare,0,h);
        auto count=[&](Seg s){return ways[s.r-s.l][s.b-s.a];};
        array<Seg,Kmax+2> todo;
        todo[0]={0,h,0,k};
        auto visit=[&](auto&& self,int len,const Set& live,U total)->void{
            out.enter();
            if(impossible(live,true)){out.rejected+=total;return;}
            if(!len){assert(total==1);out.passed++;return;}
            int pivot=0;
            for(int j=1;j<len;j++)if(count(todo[j])>count(todo[pivot]))pivot=j;
            Seg cur=todo[pivot],tail=todo[len-1];
            todo[pivot]=tail;
            int mid=(cur.l+cur.r)/2;
            U rest=total/count(cur),covered=0;
            for(int v=cur.a;v<=cur.b;v++){
                Seg L{cur.l,mid,cur.a,v},R{mid+1,cur.r,v,cur.b};
                U choices=count(L)*count(R)*rest;
                covered+=choices;
                Set next=live&get(L)&get(R)&row[mid][v];
                int end=len-1;
                if(count(L)>1)todo[end++]=L;
                if(count(R)>1)todo[end++]=R;
                assert(end<=k);
                self(self,end,next,choices);
            }
            assert(covered==total);
            todo[len-1]=tail;
            todo[pivot]=cur;
        };
        visit(visit,1,get(todo[0]),ways[h][k]);
    }
};
int main(int argc,char**){
    support_check=argc>2;
    for(int h=0;h<=H;h++)for(int i=0;i<=Kmax;i++)
        ways[h][i]=(!h || !i)?1:ways[h-1][i]+ways[h][i-1];
    Clock a(H*81+100,false),b(H*81+100,true);
    int N0,H0,K0,S,D,M,cut;
    double allow;
    while(cin>>N0>>H0>>K0>>S>>D>>M>>cut>>allow){
        Packet p(N0,H0,K0,S,D,M,cut);
        double t0=now();
        auto f=p.direct(a);
        double t1=now();
        auto g=p.projected(b);
        assert(f.size()==g.size());
        for(int t=0;t<H0;t++)for(int j=0;j<=K0;j++)assert(f[t][j].data==g[t][j].data);
        double t2=now();
        Counter x,y;
        if(cut==0){
            int last=0;
            Set selected=p.all,wrong=p.all;
            for(int t=0;t<H0;t++){
                int d;cin>>d;
                assert(d>=last && d<=K0);
                selected=selected&f[t][d];wrong=wrong&g[t][0];
                last=d;
            }
            cout<<"Q "<<selected.size()<<" "<<wrong.size();
            for(int i=0;i<N0*(N0-1)/2;i++)if(selected.bit(i))cout<<" "<<i;
            cout<<endl;
            continue;
        }
        x.deadline=now()+allow;
        bool first=true,second=true;
        try{if(argc>1)p.intervals(f,x);else p.forward(f,x);}catch(int){first=false;}
        double t3=now();
        y.deadline=t3+allow;
        try{p.middle(g,y);}catch(int){second=false;}
        double t4=now();
        if(first)assert(x.rejected+x.passed==ways[H0][K0]);
        if(second)assert(y.rejected+y.passed==ways[H0][K0]);
        if(first && second)assert(x.passed==y.passed);
        cout<<(first&&second?"OK":"CAP")<<" "<<x.nodes<<" "<<y.nodes<<" "<<digits(ways[H0][K0])
            <<" "<<digits(x.passed)<<" "<<digits(y.passed)<<" "<<(t1-t0+t3-t2)<<" "<<(t2-t1+t4-t3)<<endl;
    }
}
