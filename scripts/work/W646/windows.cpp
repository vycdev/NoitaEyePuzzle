// Read development runos and training counts. Costs in millionths of a nat.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <iostream>
#include <map>
#include <string>
#include <vector>
#include <ctime>
using namespace std;
using ll=long long;
constexpr int lengths[]={98,101,102,113,117,118,119,123,136};
int enc[64][82][82],invtab[64][82][82];
int freq[2][30*30*30*30],tot[2][30*30*30];
int alphabet[]={26,29};
int code(int a,int b,int c){return (a*30+b)*30+c;}
double cost(int lang,int a,int b,int c,int d){
    if(max({a,b,c,d})>=alphabet[lang]) return -log(1e-9);
    int ctx=code(a,b,c);
    return log((tot[lang][ctx]+alphabet[lang])*1.0/(freq[lang][ctx*30+d]+1));
}
struct Stats{
    ll n=0, same[98]={}, valid[98]={}, unresolved[9]={}, fail[9]={},tests[9]={};
    ll worst[9];
    int wm[2][4]={},rec[2]={-1,-1};
    Stats(){fill(worst,worst+9,10000000000LL);}
    void add(int i,int v,int r,int s,int a,int b){
        if(v>rec[i]){rec[i]=v;wm[i][0]=r;wm[i][1]=s;wm[i][2]=a;wm[i][3]=b;}
    }
    void dump(){
        cout<<n<<"\n";
        for(auto v:same)cout<<v<<" ";
        cout<<"\n";
        for(auto v:valid)cout<<v<<" ";
        cout<<"\n";
        for(auto &row:wm){for(auto v:row)cout<<v<<" ";cout<<"\n";}
        for(int j=0;j<9;j++)cout<<tests[j]<<" "<<unresolved[j]<<" "<<fail[j]<<" "<<worst[j]<<"\n";
    }
};
int main(int argc,char**argv){
    bool replay=argc>1;
    for(int k=0;k<64;k++)for(int p=0;p<82;p++){
        for(int x=0;x<82;x++){
            int u=(x+k/8+1+(k%8+1)*p)%82;
            enc[k][p][x]=u;
            invtab[k][p][u]=x;
        }
    }
    for(int l=0;l<2;l++){
        int n;cin>>n;
        while(n--){
            int a,b,c,d,q;cin>>a>>b>>c>>d>>q;
            int ix=code(a,b,c);
            freq[l][ix*30+d]=q;tot[l][ix]+=q;
        }
    }
    for(int l=0;l<2;l++){
        Stats st;
        for(int r=17;r<=25;r++){
            int n;cin>>n;assert(n>136);
            vector<int>x(n);
            for(int&i:x)cin>>i;
            vector<ll> pref(n+1);
            for(int i=3;i<n;i++)pref[i+1]=pref[i]+ll(ceil(1e6*cost(l,x[i-3],x[i-2],x[i-1],x[i])));
            for(int s=0;s+98<=n;s++){
                int last=8;while(s+lengths[last]>n)--last;
                ll truth[9]={};
                for(int j=0;j<=last;j++){
                    truth[j]=pref[s+lengths[j]]-pref[s+3];
                    st.tests[j]+=4032;
                }
                for(int a=0;a<64;a++){
                    int z[136]={};
                    int ca=a/8+1,cb=1+a%8;
                    int ring[13]={};
                    for(int t=1;t<lengths[last];t++){
                        if(!replay){
                            int ref=t-1-((t==1?0:x[s+t-1])+ca)%13;
                            z[t]=(x[s+t]+ca+(ref>0?cb*x[s+ref]:0))%82;
                        }else{
                            int j=(t+12)%13;
                            int p=ring[(j+13-(ring[j]+ca)%13)%13];
                            z[t]=enc[a][p][x[s+t]];
                            ring[t%13]=x[s+t];
                        }
                    }
                    for(int b=0;b<64;b++)if(a!=b){
                        ++st.n;
                        int bank[13]={}; int ra=1+b/8,rb=1+b%8;
                        int y[136]={},good=97,equal=97,errors=0,prev=0,j=0;
                        for(int t=1;t<lengths[last];t++){
                            int v;
                            if(!replay){
                                int j=t-1-(y[t-1]+ra)%13;
                                v=(z[t]+820-ra-rb*y[max(0,j)])%82;
                            }else{
                                int pos=(t+12)%13;
                                int tap=bank[(pos+13-(bank[pos]+ra)%13)%13];
                                v=bank[t%13]=invtab[b][tap][z[t]];
                            }
                            y[t]=v;
                            if(v!=x[s+t] && equal==97)equal=min(t-1,97);
                            if(v>=29){prev=t;if(good==97)good=min(t-1,97);}
                            if(t>=4){
                                if(!replay)errors+=prev>t-4;
                                else errors+=max({v,y[t-1],y[t-2],y[t-3]})>=29;
                            }
                            if(errors*20723265LL>truth[last]+10000)break;
                            if(t+1==lengths[j]){
                                ll gap=errors*20723265LL-truth[j];
                                if(gap<=10000){
                                    st.unresolved[j]++;
                                    double opt=1e9;
                                    for(int m=0;m<2;m++){
                                        double base=0;
                                        for(int u=4;u<=t;u++)base+=cost(m,y[u-3],y[u-2],y[u-1],y[u]);
                                        for(int h=0;h<29;h++)opt=min(opt,base+cost(m,h,y[1],y[2],y[3]));
                                    }
                                    gap=ll(floor(opt*1e6))-truth[j];
                                    st.fail[j]+=gap<=10000;
                                    st.worst[j]=min(st.worst[j],gap);
                                }
                                j++;
                            }
                        }
                        st.same[equal]++;st.valid[good]++;
                        st.add(0,equal,r,s,a,b);st.add(1,good,r,s,a,b);
                    }
                }
            }
        }
        st.dump();
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
