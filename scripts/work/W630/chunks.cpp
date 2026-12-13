#include <cassert>
#include <array>
#include <vector>
#include <iostream>
using namespace std;
using Bits=unsigned __int128;
const Bits ALL=(Bits(1)<<83)-1;
int population(Bits x){
    return __builtin_popcountll((unsigned long long)x)+__builtin_popcountll((unsigned long long)(x>>64));
}
Bits forward(vector<int>& y,int a,int b,int lo,int hi){
    int n=y.size();
    array<Bits,136> dp{};
    dp[0]=ALL;
    for(int t=1;t<=n;++t){
        for(int h=lo;h<=hi && h<=t;++h){
            Bits available=dp[t-h];
            if(!available) continue;
            for(int j=t-h;j<t;++j){
                // Offsets c with 0 <= y[j]-a*h-b*t-c mod 83 < 45
                int z=(y[j]-a*h-b*t-44+83*150)%83;
                Bits block=(Bits(1)<<45)-1;
                available&=((block<<z)|(block>>(83-z)))&ALL;
            }
            dp[t]|=available;
        }
        if(!dp[t] && t>=hi && !dp[t-1] && (hi==2 || !dp[t-2])) return 0;
    }
    return dp[n];
}
bool backward(vector<int>& y,int a,int b,int c,int lo,int hi){
    int n=y.size();
    bool suffix[136]={};
    suffix[n]=true;
    int gap=0;
    for(int p=n-1;p>=0;--p){
        for(int end=p+lo;end<=p+hi && end<=n;end++){
            if(!suffix[end]) continue;
            int shift=(a*(end-p)+b*end+c)%83;
            bool ok=true;
            for(int i=p;i<end;i++)
                if((y[i]+83-shift)%83>=45) ok=false;
            if(ok){ suffix[p]=true; break; }
        }
        gap=suffix[p]?0:gap+1;
        if(gap==hi) return false;
    }
    return suffix[0];
}
int main(){
    vector<vector<int>> rows(9);
    for(auto& row:rows){
        int n;cin>>n;row.resize(n);
        for(int& v:row) cin>>v;
    }
    for(int mode=0;mode<3;++mode){
        int lo=1+(mode==2),hi=3-(mode==1);
        for(int z=0;z<83;++z){
            int a=z,b=(17*z+1)%83,c=(8*z+3)%83;
            vector<int> p;
            for(int i=0;i<42;++i){
                int h=lo+i%(hi-lo+1),t=p.size()+h;
                for(int j=0;j<h;++j) p.push_back(((i+j)%45+a*h+b*t+c)%83);
            }
            assert((forward(p,a,b,lo,hi)>>c&1) && backward(p,a,b,c,lo,hi));
            p.assign(100,(z+45)%83);
            assert(!(forward(p,0,0,lo,hi)>>z&1) && !backward(p,0,0,z,lo,hi));
        }
        long joint=0;
        long counts[9]={};
        for(int a=0;a<83;++a)for(int b=0;b<83;++b){
            Bits common=ALL;
            for(int j=0;j<9;++j){
                Bits mask=forward(rows[j],a,b,lo,hi);
                for(int c=0;c<83;++c)
                    assert(bool((mask>>c)&1)==backward(rows[j],a,b,c,lo,hi));
                common&=mask;
                counts[j]+=population(mask);
            }
            joint+=population(common);
        }
        cout<<lo<<" "<<hi<<" "<<joint;
        for(auto c:counts) cout<<" "<<c;
        cout<<endl;
    }
}
