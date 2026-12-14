// Count distinct source residues only. Every schedule is supplied.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Row=vector<int>;
using Mask=bitset<83>;
using Packet=array<Row,9>;

Mask stream(const Row& y,const Row& u,const Row& v,bool X){
    Mask hits;
    int p=66,q=66;
    for(int t=0;t<(int)y.size();t++){
        int r=(y[t]+83*52-u[t]*p-v[t]*q)%83;
        hits.set(r);
        p=q; q=X?r:y[t];
    }
    return hits;
}

Mask lag(const Row& y,const string& a,const string& b,int i,int j,int h,int k,bool X){
    int hist[137]={66,66};
    bool present[83]={};
    for(int t=0;t<(int)y.size();t++){
        int left=a[(i+h*t)%a.size()]-'A'+1, right=b[(j+k*t)%b.size()]-'A'+1;
        int x=(y[t]-hist[t]*left-hist[t+1]*right)%83;
        if(x<0) x+=83;
        present[x]=true;
        hist[t+2]=X?x:y[t];
    }
    Mask m;
    for(int t=0;t<83;++t) if(present[t]) m.set(t);
    return m;
}

Row cycle(const string& s,int i,int step){
    Row v;
    for(int t=0;t<135;t++) {
        v.push_back(s[i]-64);
        i=(i+step)%s.size();
    }
    return v;
}

int main(){
    Packet packet;
    for(auto& row:packet) {
        int n; cin>>n;
        assert(0<n && n<=135);
        row.resize(n);
        for(int& v:row) cin>>v;
    }
    for(int swap=0;swap<=1;swap++) {
        string a="CORPUSHERMETICUM",b="HERMETICMUSEUM";
        if(swap) std::swap(a,b);
        int n=a.size(),m=b.size();
        for(bool X:{true,false}) {
            for(int i=0;i<n;++i) for(int h=0;h<n;++h)
            for(int j=0;j<m;++j) for(int k=0;k<m;++k) {
                Row u=cycle(a,i,h),v=cycle(b,j,k);
                bool printed=((i==0 && h==1)||(i==n-1 && h==n-1)) &&
                             ((j==0 && k==1)||(j==m-1 && k==m-1));
                Mask masks[9],all;
                int trio=83;
                cout<<swap<<' '<<X<<' '<<printed;
                for(int r=0;r<9;r++) {
                    masks[r]=stream(packet[r],u,v,X);
                    assert(masks[r]==lag(packet[r],a,b,i,j,h,k,X));
                    all |= masks[r];
                    cout<<' '<<masks[r].count();
                    for(int s=0;s<r;s++) for(int t=0;t<s;t++)
                        trio=min(trio,(int)(masks[t]|masks[s]|masks[r]).count());
                }
                cout<<' '<<trio<<' '<<all.count()<<'\n';
            }
        }
    }
}
