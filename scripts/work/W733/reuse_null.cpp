#include <array>
#include <vector>
#include <iostream>
#include <ctime>
#include <cassert>
#include <iomanip>
#include <cstdint>
using namespace std;
using bits=uint64_t;
struct Packed{
    bits allowed[82],stable;
    int period,m;
    int length,y[160];
    int first[160],second[160];
    bits mask[160],partial[160];
    long long good,classes;
    inline void add(bits w,int a,int b){
        good+=__builtin_popcountll(w);
        classes+=__builtin_popcountll(a<period&&b<period?w:w&~stable);
    }
    void run(){
        good=classes=0;
        bits w=allowed[0];
        int i=0;
        for(;i<length;i++){
            w&=allowed[y[i]];
            if(!w)break;
            mask[i]=w;
        }
        if(i==length){add(w,0,0);i--;}
        // Reuse every chart up to the first nonzero-delay contribution.
        for(;i>0;i--){
            for(int t=0;t<i;t++)first[t]=y[t];
            for(int a=1;a<m;a++){
                bits p=mask[i-1];
                int j=i;
                for(;j<length;j++){
                    first[j]=(y[j]+(m-a)*first[j-i])%m;
                    p&=allowed[first[j]];
                    if(!p)break;
                    partial[j]=p;
                }
                if(j==length){add(p,a,0);j--;}
                // Descending second lag: earlier cells still hold the one-tap result.
                for(int t=0;t<j;t++)second[t]=first[t];
                for(;j>i;j--){
                    bits prior=partial[j-1];
                    int lead=y[j]+(m-a)*first[j-i];
                    for(int b=1;b<m;b++){
                        second[j]=(lead+(m-b)*first[0])%m;
                        bits live=prior&allowed[second[j]];
                        if(!live)continue;
                        for(int t=j+1;t<length;t++){
                            int q=(y[t]+(m-a)*second[t-i]+(m-b)*second[t-j])%m;
                            second[t]=q;
                            live&=allowed[q];
                            if(!live)break;
                        }
                        if(live)add(live,a,b);
                    }
                }
            }
        }
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Packed s;
    cin>>s.m>>s.period>>s.stable;
    for(int i=0;i<s.m;i++)cin>>s.allowed[i];
    int n;
    while(cin>>n){
        for(int k=0;k<n;k++){
            cin>>s.length;assert(s.length>0&&s.length<160);
            for(int i=0;i<s.length;i++)cin>>s.y[i];
            s.run();
            cout<<s.good<<' '<<s.classes<<' ';
        }
        cout<<fixed<<setprecision(5)<<double(clock())/CLOCKS_PER_SEC<<endl;
        if(double(clock())/CLOCKS_PER_SEC>1400)break;
    }
}
