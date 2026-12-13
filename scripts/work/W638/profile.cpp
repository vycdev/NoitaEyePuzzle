// Work bound for E. Project each panel to its legal k trajectory,
// ignoring discovery identity, to locate large searches.
#include <iostream>
#include <vector>
#include <ctime>
using namespace std;
struct Panel {
    int n,w[136],u[83][83]={},calls=0;
    vector<int> out[83];
    void scan(int t,int x,int k,int lo,int hi){
        if(++calls>2000000 || t==n)return;
        for(int y:out[x]) if(u[x][y]) {
            int z=(y-(x<y)+82*30-17*t)%82;
            int l=lo,h=hi;
            if(z>=k){
                l=max(l,z-28);
                h=min(h,z-k);
                if(l>h) continue;
            }
            --u[x][y];
            scan(t+1,y,k+(z>=k),l,h);
            ++u[x][y];
            if(calls>2000000)return;
        }
    }
    void run(){
        int k=0,lo=1,hi=8;
        for(int t=1;t<n;++t) {
            int x=w[t-1],y=w[t];
            if(t>=25){
                if(!u[x][y]++)out[x].push_back(y);
                continue;
            }
            int z=(y-(x<y)+82*30-17*t)%82;
            if(z>=k){lo=max(lo,z-28);hi=min(hi,z-k);k++;}
            ++calls;
        }
        scan(25,w[24],k,lo,hi);
    }
};
int main(){
    int n,j=0,caps=0;
    long long total=0;
    while(cin>>n) {
        Panel panel;
        panel.n=n;
        for(int i=0;i<n;++i)cin>>panel.w[i];
        panel.run();
        total+=panel.calls;
        caps+=panel.calls>2000000;
        if(++j%90==0)cerr<<j<<" "<<total<<" "<<caps<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        cout<<panel.calls<<"\n";
    }
    cerr<<j<<" "<<total<<" "<<caps<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
