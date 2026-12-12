// Max-plus products of exact pooled-count capacities, no reconstruction.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace std;
constexpr int N=1027, B=16;
constexpr int minusInf=-500000000;
using Row=array<int,N+1>;
using Table=array<Row,B+1>;

Table init(){
    Table x;
    for(auto &r:x)r.fill(minusInf);
    return x;
}

Table product(const Table &x,const Table &y){
    auto z=init();
    for(int u=0;u<=B;u++)for(int v=0;v<=B;v++){
        auto &out=z[min(B,u+v)];
        int low=0,high=N;
        while(low<=N && y[v][low]==minusInf)low++;
        while(high>=low && y[v][high]==minusInf)high--;
        if(high<low)continue;
        for(int p=0;p<=N;p++)if(x[u][p]>minusInf){
            int end=min(N-p,high);
            for(int q=low;q<=end;q++)if(y[v][q]!=minusInf)
                out[p+q]=max(out[p+q],x[u][p]+y[v][q]);
        }
    }
    return z;
}

int main(){
    Row val;
    while(cin>>val[0]){
        for(int i=1;i<=N;i++)cin>>val[i];
        auto a=init();
        a[0][0]=0;
        for(int i=1;i<=26;i++){
            auto b=init();
            for(int p=0;p<=N;p++)if(val[p]!=minusInf){
                int gain=max(0,min(5,(119*p+3080)/3081)-2);
                for(int h=0;h<=B;h++){
                    auto &dst=b[min(B,h+gain)];
                    for(int t=0;t+p<=N;t++)if(a[h][t]!=minusInf)
                        dst[t+p]=max(dst[t+p],a[h][t]+val[p]);
                }
            }
            a=b;
        }
        auto x=init();
        for(int p=0;p<=N;p++){
            int cap=(119*p>6162)+(119*p>9243)+(119*p>12324);
            x[cap][p]=val[p];
        }
        auto y=product(x,x);
        auto z=product(y,y);
        auto eight=product(z,z);
        auto thirteen=product(product(eight,z),x);
        auto check=product(thirteen,thirteen);
        if(check!=a)return 2;
        for(auto &r:a)cout<<r[N]<<" ";
        cout<<endl;
    }
}
