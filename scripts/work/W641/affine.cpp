// Simultaneous support bound for any affine rank chart, independent common
// incoming registers. No ranked candidates or state traces leave the program.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
using Row=vector<int>;
using Packet=vector<Row>;
constexpr int M=83,N=135;
constexpr Bits ONE=1,ALL=(ONE<<M)-1;
int weight(Bits b){return __builtin_popcountll(b)+__builtin_popcountll(b>>64);}
struct Totals {
    long long t[3]={};
    void add(int v) {t[0]+=v<=30;t[1]+=v<=45;t[2]+=v<=54;}
    void merge(const Totals& a){for(int i=0;i<3;i++) t[i]+=a.t[i];}
};
struct Core{
    int n,A[N],B[N],P[N],Q[N],D[N];
    Bits zero[N]={},table[N][M]={};
    bool X;
    // Source responses by an ordinary stream evaluation.
    Row simulate(Row y,int p,int q,int offset){
        for(int i=0;i<(int)y.size();i++){
            int wire=(y[i]+offset)%M;
            y[i]=(wire+52*M-A[i]*p-B[i]*q)%M;
            p=q;q=X?y[i]:wire;
        }
        return y;
    }
    void setup(const Packet& packet,const string& a,const string& b,
               int i,int h,int j,int k,bool mode){
        n=0; X=mode;
        for(auto& row:packet) n=max(n,(int)row.size());
        for(int t=0;t<n;t++){
            A[t]=a[(i+2240+h*t)%a.size()]-64;
            B[t]=b[(j+2240+k*t)%b.size()]-64;
        }
        auto p=simulate(Row(n),1,0,0),q=simulate(Row(n),0,1,0),d=simulate(Row(n),0,0,1);
        for(int t=0;t<n;t++){
            P[t]=p[t];Q[t]=q[t];D[t]=d[t];
        }
        for(const auto& y:packet){
            Row plain=simulate(y,0,0,0);
            for(int t=0;t<(int)y.size();t++) zero[t]|=ONE<<plain[t];
            // Recompute the baseline via an indexed triangular solve.
            Row z{0,0};
            for(int t=0;t<(int)y.size();t++){
                int x=((y[t]-A[t]*z[t]-B[t]*z[t+1])%M+M)%M;
                z.push_back(X?x:y[t]);
                for(int s=0;s<M;s++) table[t][s]|=ONE<<((x+s)%M);
            }
        }
        for(int t=0;t<n;t++) for(int s=0;s<M;s++)
            assert(table[t][s]==(((zero[t]<<s)&ALL)|(zero[t]>>(M-s))));
    }
    int direct(int c,int p,int q){
        Bits hits=0;
        for(int t=0;t<n;t++){
            int s=(c+52*M-A[t]*p-B[t]*q)%M;
            hits|=((zero[t]<<s)&ALL)|(zero[t]>>(M-s));
            p=q; q=X?s:c;
            if(t%8==7 && weight(hits)>54) return 55;
        }
        return min(55,weight(hits));
    }
    int replay(int c,int p,int q){
        Bits seen=0;
        // Visit the complete-panel tail first on long packets.
        int top=min(n,97);
        for(int t=top-1;t>=0;t--){
            seen|=table[t][(P[t]*p+Q[t]*q+D[t]*c)%M];
            if((top-t)%8==0 && weight(seen)>54) return 55;
        }
        for(int t=top;t<n;t++) seen|=table[t][(P[t]*p+Q[t]*q+D[t]*c)%M];
        return min(55,weight(seen));
    }
    Totals count(const Packet& packet,bool small){
        Totals stats;
        for(int c=0;c<M;c++){
            if(!X){
                Bits tail=0,other=0;
                for(int t=2;t<n;t++){
                    int z=(c*(2*M+1-A[t]-B[t]))%M;
                    tail|=((zero[t]<<z)&ALL)|(zero[t]>>(M-z));
                    other|=table[t][D[t]*c%M];
                    assert(!P[t] && !Q[t]);
                }
                assert(tail==other);
                if(weight(tail)>54) continue;
            }
            for(int p=0;p<M;p++) for(int q=0;q<M;q++){
                int val=direct(c,p,q);
                assert(val==replay(c,p,q));
                if(small){
                    Bits z=0;
                    for(auto& y:packet) for(int x:simulate(y,p,q,c)) z|=ONE<<x;
                    assert(val==min(55,weight(z)));
                }
                stats.add(val);
            }
        }
        return stats;
    }
};
int main(){
    int full,r;
    while(cin>>full>>r){
        Packet packet(r);
        for(auto& row:packet){
            int n;cin>>n;
            row.resize(n);
            for(int& v:row) cin>>v;
        }
        for(bool X:{true,false}){
            string a="CORPUSHERMETICUM",b="HERMETICMUSEUM";
            Totals stats;
            int jobs=0;
            for(int sw=0;sw<2;sw++,swap(a,b))
            for(int i=0;i<(int)a.size();i++) for(int h:{1,-1})
            for(int j=0;j<(int)b.size();j++) for(int k:{1,-1}){
                if(!full && jobs) continue;
                Core test{};
                test.setup(packet,a,b,i,h,j,k,X);
                stats.merge(test.count(packet,r==2));
                jobs++;
            }
            cout<<jobs;
            for(long long v:stats.t) cout<<' '<<v;
            cout<<endl;
        }
    }
}
