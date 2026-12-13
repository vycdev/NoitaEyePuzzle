#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
struct Borders{
    string s;
    bool before[60]{};
    int sign[1600]{},type[84]{};
    vector<int> row;
    int p,j;
    void go(int i,int q,int prev,int parity,long long pairs,long long skips){
        if(i==s.size()){
            cout<<p<<' '<<j<<' '<<pairs<<' '<<skips<<'\n';
            return;
        }
        if(q+(s.size()-i+1)/2>row.size())return;
        for(int pad=0;pad<=before[i];pad++)if(q+pad<row.size()){
            int x=row[q+pad]+1;
            for(int w=1;w<=2&&i+w<=s.size();w++){
                int key=s[i]-'A'+1;
                if(w==2)key=key*27+s[i+1]-'A'+1;
                int flag=prev==key?1-parity:0;
                int v=key*2+flag;
                if((sign[v]&&sign[v]!=x)||(type[x]&&type[x]!=v))continue;
                bool fresh=!sign[v];
                sign[v]=x;type[x]=v;
                go(i+w,q+pad+1,key,flag,pairs|((w-1LL)<<i),skips|((long long)pad<<i));
                if(fresh)sign[v]=type[x]=0;
            }
        }
    }
    void run(){
        string w;
        for(int i=0;i<6;i++){
            cin>>w;
            before[s.size()]=i>0;
            s+=w;
        }
        int count;cin>>count;
        for(p=0;p<count;p++){
            int n;cin>>n;row.resize(n);for(int& x:row)cin>>x;
            for(j=0;j<n;j++)go(0,j,0,0,0,0);
        }
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Borders b;b.run();return 0;
}
