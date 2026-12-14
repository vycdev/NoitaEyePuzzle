// Follow-up 2. Intersect phase sets required by parallel edges, then check
// the full additive systems. One menu row at a time; phases are raw calls.
#include "decision.hpp"
#include <iostream>
#include <fstream>
#include <string>
#include <ctime>
#include <sys/resource.h>
using namespace feedback;
constexpr int L=80, PAIRS=L*(L-1)/2;
constexpr uint64_t P=2147483647;
using Row=array<uint8_t,L>;
using Perm=array<uint8_t,82>;
using W=uint64_t;
struct Source {
    int a;
    vector<uint8_t> text;
    vector<int> offsets;
    void read(){
        int n,k;
        cin>>a>>n>>k;
        assert(0<a && a<=MAXA);
        text.resize(n); offsets.resize(k);
        for(auto& c:text){int v;cin>>v;assert(cin && v>=0 && v<a); c=v;}
        for(auto& i:offsets){cin>>i;assert(cin && i>=0 && i+L<=n);}
    }
};
W power(W b,int k){
    W s=1;
    for(;k;k>>=1,b=b*b%P)if(k&1)s=s*b%P;
    return s;
}
struct Clock {
    vector<int> digits;
    vector<Perm> q,inv;
    W origin=0;
    int count=0;
    void prepare(int n,W s,bool second){
        if(origin==s && n==count)return;
        origin=s;count=n;
        int span=n+81*(L-1);
        vector<W> draws(span+81);
        digits.resize(span);
        q.resize(span);inv.resize(span);
        for(int i=0;i<int(draws.size());i++)
            draws[i]=second?(origin*power(16807,i+1)%P):(s=s*16807%P);
        for(int i=0;i<span;i++){
            Perm f; iota(f.begin(),f.end(),0);
            if(!second){
                digits[i]=(81*draws[i]+P/2)/P;
                for(int j=81;j>=1;j--){
                    int k=(j*draws[i+81-j]+P/2)/P;
                    swap(f[j],f[k]);
                }
                q[i]=f;for(int j=0;j<82;j++) inv[i][f[j]]=j;
            }else{
                digits[i]=(162*draws[i]+P)/(2*P);
                // Reverse the transpositions to construct Q^-1 directly.
                for(int j=1;j<=81;j++){
                    int k=(2*j*draws[i+81-j]+P)/(2*P);
                    swap(f[k],f[j]);
                }
                inv[i]=f; for(int j=0;j<82;j++)q[i][f[j]]=j;
            }
        }
    }
    void unmask(vector<Row>& z,Row y,char law,bool second) const {
        z.resize(count);
        if(second)for(int t=0;t<L;t++) for(int p=count-1;p>=0;p--){
            if(law=='R') z[p][t]=(y[t]-digits[p+t]+82)%82;
            else z[p][t]=(law=='W'?inv:q)[p+t*81][y[t]];
        }
        else for(int p=0;p<count;p++)for(int t=0;t<L;t++){
            if(law=='R') z[p][t]=(y[t]+82-digits[p+t])%82;
            else z[p][t]=(law=='I'?q:inv)[81*t+p][y[t]];
        }
    }
};
inline int pair_id(int i,int j){return i*(i-1)/2+j;}
struct PhaseIndex {
    int n,blocks;
    vector<W> words;
    vector<int> list[PAIRS];
    W *at(int pair){return words.data()+size_t(pair)*blocks;}
    PhaseIndex(const vector<Row>& z,bool second):n(z.size()),blocks((n+63)/64),words(PAIRS*blocks){
        for(int p=0;p<n;p++){
            if(second){
                int last[82],prev[L];
                fill_n(last,82,-1);
                for(int i=0;i<L;i++){
                    int v=z[p][i];
                    for(int j=last[v];j!=-1;j=prev[j]){
                        int k=pair_id(i,j);
                        list[k].push_back(p);at(k)[p/64]|=W(1)<<(p%64);
                    }
                    prev[i]=last[v];last[v]=i;
                }
            }else{
                for(int i=1;i<L;i++)for(int j=0;j<i;j++)
                    if(z[p][i]==z[p][j])at(pair_id(i,j))[p/64]|=W(1)<<(p%64);
            }
        }
    }
    template<class Emit> void walkA(const uint8_t* w,int a,int d,Emit emit) {
        int first[(MAXA+1)*MAXA];fill_n(first,(a+1)*a,-1);
        W *required[L];int k=0;
        for(int i=0;i<L;i++){
            int edge=(i<d?a:w[i-d])*a+w[i];
            int& j=first[edge];
            if(j<0)j=i;else required[k++]=at(pair_id(i,j));
        }
        if(!k){for(int p=0;p<n;p++)emit(p);return;}
        for(int b=0;b<blocks;b++){
            W flags=required[0][b];
            if(k>1)flags&=required[1][b];
            if(!flags)continue;
            for(int t=2;t<k && flags;t++)flags&=required[t][b];
            while(flags){
                emit(64*b+__builtin_ctzll(flags));flags&=flags-1;
            }
        }
    }
    template<class Emit> void walkB(const uint8_t* w,int a,int d,Emit emit) {
        // Consecutive pairs in each equal-edge list in reverse. Iterate
        // the rarest incidence list; no dense word intersection.
        int next[MAXA],more[L],pairs[L],k=0;
        fill_n(next,a,-1);
        for(int i=L-1;i>=0;i--){
            int c=w[i],h=i<d?a:w[i-d];
            for(int j=next[c];j>=0;j=more[j]){
                if((j<d?a:w[j-d])==h){
                    pairs[k++]=pair_id(j,i);break;
                }
            }
            more[i]=next[c];next[c]=i;
        }
        if(!k){for(int p=0;p<n;p++)emit(p);return;}
        for(int j=1;j<k;j++)if(list[pairs[j]].size()<list[pairs[0]].size())swap(pairs[j],pairs[0]);
        W *col[L];
        for(int j=1;j<k;j++)col[j]=at(pairs[j]);
        for(int p:list[pairs[0]]){
            W flag=W(1)<<(p&63);int b=p/64,j=1;
            for(;j<k;j++)if(!(col[j][b]&flag))break;
            if(j==k)emit(p);
        }
    }
};
double cpu(){return double(clock())/CLOCKS_PER_SEC;}
int main(int argc,char** argv){
    rlimit lim{1500,1500};assert(!setrlimit(RLIMIT_CPU,&lim));
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==3);
    bool second=argv[1][0]=='B';
    Test test=second?linear<82>:graph<82>;
    ofstream out(argv[2],ios::binary);
    Source book[2];for(auto& b:book)b.read();
    string tag;int n;W s;char law;
    Clock clock;
    while(cin>>tag>>s>>n>>law){
        clock.prepare(n,s,second);
        vector<Row> z[2]; W hash=0;
        using Cell=pair<int,int>; // phase, offset index
        vector<Cell> keep[2][4][2];
        for(int p=0;p<2;p++){
            Row y;for(auto& v:y){int r;cin>>r;assert(cin && r>=0 && r<82);v=r;}
            clock.unmask(z[p],y,law,second);
            for(auto& w:z[p])for(auto t:w)hash=hash*1000003+t;
            PhaseIndex idx(z[p],second);
            for(int i=0;i<2;i++)for(int d=1;d<=4;d++){
                auto& b=book[i];
                auto& retained=keep[i][d-1][p];
                int counts[4]{};
                for(int j=0;j<(int)b.offsets.size();j++){
                    auto w=b.text.data()+b.offsets[j];
                    auto visit=[&](int phase){
                        Trial u{w,z[p][phase].data(),d};
                        Reason r=test(equations(b.a,u,L));
                        counts[r]++;
                        out.write((char*)&j,sizeof j);out.write((char*)&phase,sizeof phase);out.put(r);
                        if(r==PASS)retained.emplace_back(phase,j);
                    };
                    if(second)idx.walkB(w,b.a,d,visit);else idx.walkA(w,b.a,d,visit);
                    if(!(j%8192) && cpu()>1485)return 2;
                }
                cout<<tag<<" "<<p<<" "<<i<<" "<<d;
                for(int v:counts)cout<<" "<<v;
                cout<<"\n";
            }
        }
        for(int i=0;i<2;i++)for(int d=1;d<=4;d++){
            auto& b=book[i];
            auto& l=keep[i][d-1][0];auto& r=keep[i][d-1][1];
            sort(l.begin(),l.end());sort(r.begin(),r.end());
            long long done=0,passed=0;int last=-1,k=0;bool cap=false;
            for(auto [phase,j]:l){
                if(last!=phase){last=phase;k=0;}
                auto it=lower_bound(r.begin(),r.end(),Cell{phase,0});
                for(;it!=r.end() && it->first==phase;it++){
                    if(k==2000000){cap=true;break;}
                    k++;done++;
                    Trial u{b.text.data()+b.offsets[j],z[0][phase].data(),d};
                    Trial v{b.text.data()+b.offsets[it->second],z[1][phase].data(),d};
                    if(second)swap(u,v);
                    auto m=test(equations(b.a,u,L,v));
                    passed+=m==PASS;out.put(m);
                    if(!(k%8192) && cpu()>1485)return 2;
                }
            }
            cout<<tag<<" J "<<i<<" "<<d<<" "<<done<<" "<<passed<<" "<<cap<<"\n";
        }
        assert(out.good());
        cout<<"end "<<tag<<" "<<hash<<" "<<cpu()<<endl;
    }
}
