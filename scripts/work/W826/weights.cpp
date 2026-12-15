// All sums of four arbitrary lag weights. Bit v represents one row constant.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
using namespace std;
using B=uint32_t;
using Vec=array<B,8>;
constexpr int M=30,N=160;
struct Check {
    int a,n,len[9],d[N],D[M][82],F[M][M],seq[9][N];
    B left[9][N][M],right[9][N][M];
    B all;
    bool read(){
        if(!(cin>>a>>n)) return false;
        assert(2<=a && a<=M && n<=9);
        all=(1u<<a)-1;
        for(int i=0;i<N;i++) cin>>d[i];
        for(int i=0;i<a;i++){
            for(int j=0;j<a;j++) cin>>F[i][j];
            for(int y=0;y<82;y++) cin>>D[i][y];
        }
        for(int p=0;p<n;p++){
            cin>>len[p];
            assert(2<=len[p] && len[p]<=N);
            for(int t=0;t<len[p];t++){
                cin>>seq[p][t];
                int y=seq[p][t];
                for(int x=0;x<a;x++){
                    B f=0,b=0;
                    for(int v=0;v<a;v++) if(D[(v+x+d[t])%a][y]>=0) f|=1u<<v;
                    for(int r=0;r<a;r++) if(find(F[r],F[r]+a,y)!=F[r]+a)
                        b|=1u<<((r+2*a-x-d[t])%a);
                    left[p][t][x]=f;
                    right[p][t][x]=b;
                }
            }
        }
        return true;
    }
    // Before the read choose the most recent bit. Forget the oldest
    // afterwards. Entries of next are indexed by the newest three bits.
    B forward(int p,const int *z,B candidates){
        Vec cur;
        cur.fill(candidates);
        for(int t=1;t<len[p];t++){
            Vec next;
            B any=0;
            const B *row=left[p][t];
            for(int i=0;i<8;i++){
                next[i]=(cur[i/2]&row[z[i]])|(cur[i/2+4]&row[z[i+8]]);
                any|=next[i];
            }
            if(!any) return 0;
            cur=next;
        }
        B result=0;
        for(auto x:cur) result|=x;
        return result;
    }
    // Work back from the end. Take the union for the two choices of
    // the newest bit, grouped by the three older bits.
    B reverse(int p,const int *z,B v){
        B buf[2][8];
        fill_n(buf[0],8,v);
        int k=0;
        for(int t=len[p]-1;t>=1;t--){
            auto r=right[p][t];
            auto old=buf[k];
            auto prev=buf[k^1];
            B found=0;
            for(int h=0;h<16;h+=2){
                prev[h/2]=(r[z[h]]&old[h%8])|(r[z[h+1]]&old[(h+1)%8]);
                found|=prev[h/2];
            }
            if(!found || t==1) return found;
            k^=1;
        }
        return v;
    }
    void run(){
        int tuples=a*a*a*a,processed=0;
        long long remain[9]{},total=0;
        double cpu[2]{};
        int w[4],v0;
        cin>>v0;
        for(int i=0;i<4;i++) cin>>w[i];
        if(v0>=0){
            int z[16]{};
            for(int i=0;i<16;i++) for(int j=0;j<4;j++) if(i&(1<<j)) z[i]=(z[i]+w[j])%a;
            for(int p=0;p<n;p++){
                assert(forward(p,z,1u<<v0)==(1u<<v0));
                assert(reverse(p,z,1u<<v0)==(1u<<v0));
            }
        }
        // Compare both decisions for every representative, in blocks.
        for(int lo=0;lo<tuples;lo+=4096){
            int hi=min(tuples,lo+4096);
            B decisions[4096][9];
            int multiplicity[4096]{};
            for(int code=lo;code<hi;code++){
                int opposite=0;
                for(int x=code,i=1;i<tuples;i*=a,x/=a)
                    opposite+=((a-x%a)%a)*i;
                multiplicity[code-lo]=opposite<code ? 0 : opposite==code ? 1 : 2;
            }
            for(int side=0;side<2;side++){
                auto start=clock();
                for(int code=lo;code<hi;code++){
                    int copies=multiplicity[code-lo];
                    if(!copies) continue;
                    int z[16]{};
                    if(!side){
                        int q=code;
                        for(int power=1;power<=8;power*=2){
                            int w=q%a;
                            q/=a;
                            for(int i=0;i<power;i++) z[power+i]=(z[i]+w)%a;
                        }
                    } else {
                        int w[4]={code%a,(code/a)%a,(code/(a*a))%a,code/(a*a*a)};
                        for(int h=1;h<16;h++)
                            z[h]=((h&1)*w[0]+((h>>1)&1)*w[1]+((h>>2)&1)*w[2]+(h>>3)*w[3])%a;
                    }
                    B v=all;
                    for(int p=0;p<n && v;p++){
                        if(!side){
                            v=forward(p,z,v);
                            decisions[code-lo][p]=v;
                            remain[p]+=copies*__builtin_popcount(v);
                        } else {
                            v=reverse(p,z,v);
                            assert(v==decisions[code-lo][p]);
                        }
                    }
                    if(!side){
                        total+=a*copies;
                        processed++;
                        if(a<=5) cout<<code<<':'<<v<<' ';
                    }
                }
                cpu[side]+=double(clock()-start)/CLOCKS_PER_SEC;
            }
        }
        assert(total==1LL*a*tuples);
        cout<<processed<<' '<<total;
        for(int p=0;p<n;p++) cout<<' '<<remain[p];
        cout<<' '<<cpu[0]<<' '<<cpu[1]<<endl;
    }
};
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    Check c;
    while(c.read()) c.run();
}
