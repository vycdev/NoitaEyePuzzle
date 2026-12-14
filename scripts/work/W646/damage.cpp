// stdin: case a b followed by nine (length, text, wire) records.
// Channel 0 changes displayed rank, 1 changes clocked index.
#include <iostream>
#include <algorithm>
#include <cassert>
#include <array>
using namespace std;
using Row=array<int,150>;
int chart[83][82], inverse_chart[83][83];
struct Stats {
    long long total=0,bad=0,loss=0,legal=0,index2=0,wire2=0,dam=0,one=0,
        peak=0,last=0,rejoin=0,letters=0,gap=0,reach[3]={},late[3]={},at[3]={};
    void print(){
        cout<<total<<' '<<bad<<' '<<loss<<' '<<legal<<' '<<index2<<' '<<wire2<<' '
            <<dam<<' '<<one<<' '<<peak<<' '<<last<<' '<<rejoin<<' '<<letters<<' '<<gap;
        for(int i=0;i<3;i++) cout<<' '<<reach[i]<<' '<<late[i]<<' '<<at[i];
        cout<<'\n';
    }
};
int main(){
    for(int p=0;p<83;p++)for(int q=0,r=0;q<83;q++)if(q!=p){
        inverse_chart[p][q]=r;
        chart[p][r++]=q;
    }
    int id,a,b;
    while(cin>>id>>a>>b){
        Row x[9],w[9],freq={};
        int ns[9];
        for(int j=0;j<9;j++){
            cin>>ns[j];
            for(int t=0;t<ns[j];t++)cin>>x[j][t];
            for(int t=0;t<ns[j];t++){cin>>w[j][t];freq[w[j][t]]++;}
            assert(w[j][0]==66);
        }
        assert(*min_element(freq.begin(),freq.begin()+83)>0);
        Stats s[2];
        for(int j=0;j<9;j++){
            int n=ns[j];
            Row X=x[j],W=w[j],R={};
            X[0]=0;
            for(int t=1;t<n;t++){
                int k=t-1-(X[t-1]+a)%13;
                R[t]=(X[t]+b*X[max(0,k)]+a+17*t)%82;
                assert(chart[W[t-1]][R[t]]==W[t]);
            }
            int base[13]={};
            for(int i=1;i<n;i++){
                for(int alt=0;alt<82;alt++)if(alt!=R[i]){
                    for(int mode=0;mode<2;mode++){
                        auto &h=s[mode]; h.total++;
                        int y=chart[W[i-1]][alt];
                        if(!mode && i+1<n && y==W[i+1]){h.bad++;continue;}
                        Row wire=W,r=R,F=freq;
                        int nw=0,nr=0;
                        for(int t=i;t<n;t++){
                            if(mode)wire[t]=chart[wire[t-1]][t==i?alt:R[t]];
                            else if(t==i)wire[t]=y;
                            F[W[t]]--;F[wire[t]]++;
                            r[t]=wire[t]-(wire[t]>wire[t-1]);
                            nw+=wire[t]!=W[t];
                            nr+=r[t]!=R[t];
                            if(t>i && wire[t]==W[t])break;
                        }
                        assert(mode?nr==1:nw==1);
                        if(*min_element(F.begin(),F.begin()+83)==0){h.loss++;continue;}
                        Row u=X;
                        int ring[13];copy(base,base+13,ring);
                        int errors=0,last=i,peak=0,at=0,gap=0;
                        for(int t=i;t<n;t++){
                            int k=t-1-(u[t-1]+a)%13;
                            u[t]=(r[t]+82*40-17*t-b*u[max(0,k)]-a)%82;
                            // Independent ring. Look up incoming rank, verify by
                            // forward addition in the physical deletion list.
                            int delay=1+(ring[(t+12)%13]+a)%13;
                            int offset=17*t+b*ring[(t+13-delay)%13]+a;
                            int z=inverse_chart[wire[t-1]][wire[t]];
                            int v=(z+82-offset%82)%82;
                            assert(v==u[t]&&chart[wire[t-1]][(offset+v)%82]==wire[t]);
                            ring[t%13]=v;
                            if(v!=X[t]){
                                errors++;gap=max(gap,t-last);last=t;
                                peak=max(peak,v);
                                for(int l=0;l<3;l++)if(t-i==(13<<l))at|=1<<l;
                            }
                        }
                        assert(errors>0 && gap<=13);
                        h.legal++;h.index2+=nr>1;h.wire2+=nw>1;
                        h.dam+=errors;h.one+=errors==1;h.peak=max<long long>(h.peak,errors);
                        h.last+=last-i;h.rejoin+=n-1-last>=13;h.letters+=peak<29;h.gap+=gap==13;
                        for(int l=0;l<3;l++)if(n-1-i>=(13<<l)){
                            h.reach[l]++;h.late[l]+=last-i>=(13<<l);h.at[l]+=(at>>l)&1;
                        }
                    }
                }
                base[i%13]=X[i];
            }
        }
        for(int m=0;m<2;m++){cout<<id<<' '<<a<<' '<<b<<' '<<m<<' ';s[m].print();}
        cout.flush();
    }
}
