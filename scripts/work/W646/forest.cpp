// Oracle supplied-delay forest versus changing selector and fixed chains.
#include <iostream>
#include <cassert>
#include <ctime>
#include <algorithm>
using namespace std;
struct Stats{
    long long n=0,errors=0,late[3]={},one=0,more=0,less=0,equal=0;
    void add(int e,int last){
        n++;errors+=e;one+=e==1;
        for(int i=0;i<3;i++)late[i]+=last>=(13<<i);
    }
    void dump(){
        cout<<n<<" "<<errors<<" "<<one;
        for(auto v:late)cout<<" "<<v;
        cout<<" "<<more<<" "<<less<<" "<<equal<<"\n";
    }
};
int main(){
    int id,a,b;
    while(cin>>id>>a>>b){
        Stats stats[15];
        for(int j=0;j<9;j++){
            int n,x[136]={},z[136]={},tap[136]={},sub[136]={},far[136]={};
            cin>>n;
            for(int i=1;i<=n;i++){
                cin>>x[i];
                tap[i]=max(0,i-1-(x[i-1]+a)%13);
                z[i]=(x[i]+b*x[tap[i]]+a)%82;
                sub[i]=1;far[i]=i;
            }
            for(int i=n;i>=1;i--){
                sub[tap[i]]+=sub[i];
                far[tap[i]]=max(far[tap[i]],far[i]);
            }
            for(int i=1;i<=n;i++){
                int y[136]={},u[136]={};
                copy(x,x+i,y);copy(x,x+i,u);
                for(int e=1;e<82;e++){
                    int errors=0,last=0,oracle=0,end=0;
                    for(int t=i;t<=n;t++){
                        int rank=z[t]+(t==i?e:0);
                        y[t]=(rank+820-a-b*y[max(0,t-1-(y[t-1]+a)%13)])%82;
                        u[t]=(rank+820-a-b*u[tap[t]])%82;
                        if(x[t]!=y[t]){errors++;last=t-i;}
                        if(x[t]!=u[t]){oracle++;end=t-i;}
                    }
                    stats[0].add(errors,last);
                    stats[1].add(oracle,end);
                    bool killed=(e==41&&b%2==0);
                    assert(oracle==(killed?1:sub[i]) && end==(killed?0:far[i]-i));
                    if(errors>oracle)stats[0].more++;
                    else if(errors<oracle)stats[0].less++;
                    else stats[0].equal++;
                    for(int d=1;d<=13;d++){
                        int count=killed?1:1+(n-i)/d;
                        int k=0;
                        for(int v=e;v&&i+k*d<=n;v=(820-b*v)%82)++k;
                        assert(k==count);
                        stats[1+d].add(count,(count-1)*d);
                    }
                }
            }
        }
        for(auto &s:stats)s.dump();
        cout.flush();
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
