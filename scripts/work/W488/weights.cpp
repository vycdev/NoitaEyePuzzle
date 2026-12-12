// Universal support tests. No primer parameters are enumerated.
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <bitset>
#include <string>
#include <cassert>
using namespace std;
using B=unsigned __int128;
using F=bitset<83>;
using Rows=vector<vector<int>>;
int mod(int x){return (x%83+83)%83;}
int sizeB(B x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Metric {
    int width=0, over30=0, over45=0;
    void add(int v){
        width=max(width,v);
        over30+=max(0,v-30);
        over45+=max(0,v-45);
    }
};
struct Totals {
    int n=0,w=83,e30=9999,e45=9999,pairs=0,s30=0,s45=0;
    void accept(const Metric &x,int cert) {
        ++n; w=min(w,x.width); e30=min(e30,x.over30); e45=min(e45,x.over45);
        pairs+=x.width<=45; s30+=cert<=30; s45+=cert<=45;
    }
    void emit() const{
        cout<<n<<" "<<w<<" "<<e30<<" "<<e45<<" "<<pairs<<" "<<s30<<" "<<s45<<"\n";
    }
};
int pairs(const vector<B>& sets,int width){
    for(int i=0;i<int(sets.size());i++) for(int j=0;j<i;j++){
        B v=sets[j];
        int low=83;
        for(int z=0;z<83;z++){
            low=min(low,sizeB(sets[i]|v));
            if(low<=width)break;
            v=(v>>1)|((v&1)<<82);
        }
        width=max(width,low);
        if(width>45) return 46;
    }
    return width;
}
int holes(const vector<F>& a,int width){
    for(int j=int(a.size())-1;j>=0;j--)for(int i=j+1;i<int(a.size());i++){
        int most=0;
        for(int k=0;k<83;k++){
            F shifted=(a[i]<<k)|(a[i]>>(83-k));
            most=max(most,int((a[j]&shifted).count()));
        }
        width=max(width,83-most);
        if(width>45)return 46;
    }
    return width;
}
struct Cell {int tag,x,y,z,g;};
void test(const Rows &rows,string key,int r,bool synthetic,int b0,int d0,int f0){
    int m=key.size();
    string letters=key;
    sort(letters.begin(),letters.end());
    letters.erase(unique(letters.begin(),letters.end()),letters.end());
    int n=letters.size()*(r<0?2:1);
    // Expand every cell into an affine form by walking backwards.
    vector<Cell> cells;
    for(const auto& row:rows)for(int t=3*m;t<int(row.size());t++){
        int x=0,y=0,z=0;
        for(int i=t,k=1;i>=0;i-=m,k*=r){
            x+=row[i]*k;
            if(i>=m){y-=row[i-1]*k; z-=row[i-m]*k;}
        }
        int g=t/m;
        int tag=letters.find(key[t%m])+(r<0 && g%2?letters.size():0);
        cells.push_back({tag,mod(x),mod(y),mod(z),r<0?0:g});
    }
    Totals all;
    vector<B> a(n);
    vector<F> h(n);
    for(int b=0;b<83;b++)for(int d=0;d<83;d++)for(int f=0;f<(r>0?83:1);f++){
        if(synthetic && (b!=b0 || d!=d0 || (r>0 && f!=f0)))continue;
        fill(a.begin(),a.end(),B(0));
        for(auto& row:rows){
            int p[16]={};
            for(int t=0;t<int(row.size());t++){
                int i=t%m;
                p[i]=t<m?row[t]:mod(row[t]-b*row[t-1]-d*row[t-m]+r*p[i]+f);
                if(t>=3*m){
                    int tag=letters.find(key[i])+(r<0 && (t/m)%2?letters.size():0);
                    a[tag]|=B(1)<<p[i];
                }
            }
        }
        for(auto& v:h)v.set();
        for(auto c:cells)h[c.tag].reset((c.x+b*c.y+d*c.z+f*c.g)%83);
        Metric x,y;
        for(int i=0;i<n;i++){
            int u=sizeB(a[i]),v=83-h[i].count();
            assert(u==v);
            x.add(u); y.add(v);
        }
        int p=x.width>45?46:pairs(a,x.width);
        int q=y.width>45?46:holes(h,y.width);
        assert(p==q);
        if(synthetic)assert(p<=30);
        all.accept(x,p);
    }
    all.emit();
}
int main(){
    int n,r,b,d,f;
    string key;
    while(cin>>key>>r>>b>>d>>f>>n){
        Rows packet(n);
        for(auto &row:packet){
            int len;
            cin>>len;
            row.resize(len);
            for(auto& x:row)cin>>x;
        }
        test(packet,key,r,b>=0,b,d,f);
    }
}
