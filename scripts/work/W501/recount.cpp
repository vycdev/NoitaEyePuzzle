#include <array>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using U = uint64_t;
struct Triple {
    // Every run has nine zeros before the next run. Four machine words
    // are sufficient for 182 positions plus 8 internal pads of nine.
    U bits[4]={};
    unsigned char counts[9]={};
    void set(int j,int x){
        bits[x/64]|=U(1)<<(x%64);
        counts[j]++;
    }
};
Triple operator+(const Triple&a,const Triple&b){
    Triple z;
    for(int i=0;i<4;i++)z.bits[i]=a.bits[i]|b.bits[i];
    for(int i=0;i<9;i++)z.counts[i]=a.counts[i]+b.counts[i];
    return z;
}
int band(const Triple&z){
    int n=0;
    U prior=0;
    for(int j=0;j<4;j++){
        U u=z.bits[j];
        U recent=(u<<1)|(prior>>63)|(u<<2)|(prior>>62);
        U far=0;
        for(int d=3;d<=9;d++)far|=(u<<d)|(prior>>(64-d));
        n+=__builtin_popcountll(u&~recent&far);
        prior=u;
    }
    return n;
}
long double survival(int n,int k,int t){
    long double v=1;
    for(int i=0;i<t;i++){
        if(n-i<=k)return 0;
        v*=static_cast<long double>(n-k-i)/(n-i);
    }
    return v;
}
double mass[9][84];
struct Result { int gaps,success; double val; };
Result score(const Triple& z){
    double expected=0;
    int g=0;
    for(int i=0;i<9;i++){
        int k=z.counts[i];
        g+=max(0,k-1);
        expected+=mass[i][k];
    }
    if(g<6)return {g,0,-2};
    int b=band(z);
    return {g,b,(b-expected)/g};
}
int main(){
    string arm;
    int id,rep;
    while(cin>>arm>>id>>rep){
        for(int j=0,x;j<32;j++)cin>>x;
        Triple labels[83];
        int run=0,start=0;
        for(int i=0;i<9;i++){
            int length,n;
            cin>>length;
            vector<int> v(length);
            for(auto& c:v)cin>>c;
            cin>>n;
            while(n--){
                int l,r;
                cin>>l>>r;
                if(i>=4)continue;
                if(run>=9 || start+r-l>256)return 2;
                for(int j=l;j<r;j++)labels[v[j]].set(run,start+j-l);
                for(int k=2;k<=r-l;k++)
                    mass[run][k]=(k-1)*(survival(r-l,k,2)-survival(r-l,k,9));
                start+=r-l+9;
                run++;
            }
        }
        if(arm!="forcedP")continue;
        if(start!=263 || run!=9)return 3;
        vector<Triple> suffix;
        int offset[83];
        for(int d=3;d<81;d++){
            offset[d]=suffix.size();
            for(int e=d+1;e<82;e++)for(int f=e+1;f<83;f++)
                suffix.push_back(labels[d]+labels[e]+labels[f]);
        }
        double planted=score(labels[0]+labels[1]+labels[2]+suffix[0]).val,best=-2;
        long visits=0,legal=0,beat=0,ties=0,perfect=0;
        int maxg=0;
        for(int c=2;c<=79;c++)for(int a=0;a<c;a++)for(int b=a+1;b<c;b++){
            Triple left=labels[a]+labels[b]+labels[c];
            for(int j=offset[c+1];j<(int)suffix.size();j++){
                auto s=score(left+suffix[j]);
                visits++;
                if(s.gaps<6)continue;
                legal++;
                best=max(best,s.val);
                beat+=s.val>planted+1e-13;
                ties+=abs(s.val-planted)<=1e-13;
                if(s.success==s.gaps){
                    if(s.gaps>maxg){maxg=s.gaps;perfect=0;}
                    perfect+=s.gaps==maxg;
                }
            }
        }
        cout<<setprecision(16)<<id<<" "<<visits<<" "<<legal<<" "<<beat<<" "<<ties<<" "
            <<planted<<" "<<best<<" "<<maxg<<" "<<perfect<<endl;
        if(double(clock())/CLOCKS_PER_SEC>=1500)return 5;
    }
}
