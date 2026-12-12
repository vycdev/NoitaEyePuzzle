#include "common.hpp"
struct Count{
    int f[20]={},adj[20]={},sum=0;
    int val(int x){int k=x<8?1:3;return min(f[x],k+min(k,adj[x]));}
    void change(const V&z,int i,int d){
        int x=z[i]; sum-=val(x);f[x]+=d;
        if(i&&x==z[i-1])adj[x]+=d;
        sum+=val(x);
    }
};
int maxbound(const V&z,int a,int l){
    array<int,20> end{},marks{},freq{};
    for(int i=a;i<a+l;i++){
        int x=z[i];
        if((i==a&&a&&z[i-1]==x)||(i>a&&end[x]==i))marks[x]++;
        end[x]=i+1;freq[x]++;
    }
    int sum=0;
    for(int x=0;x<20;x++){
        int k=x<8?1:3;
        sum+=min({freq[x],2*k,k+marks[x]});
    }
    return sum;
}
struct Cell{int current=0,f=0;};
Cell pairs1[83][20],pairs2[16][83];
int era=0;
pair<int,int> defects(const int*z,const int*v,const V&y){
    int u[83]={},w[16]={},g=0,b=0;++era;
    auto add=[](Cell &c,int &hi,int &cost){
        if(c.current!=era)c={era,0};
        if(++c.f>hi)hi++;
        else ++cost;
    };
    for(int i=0;i<int(y.size());i++){
        add(pairs1[y[i]][z[i]],u[y[i]],g);
        if(z[i]<8)add(pairs2[v[i]][y[i]],w[v[i]],b);
    }
    return {b,g};
}
// Build lists of partner values and find largest cliques by direct comparisons.
struct Lists{
    int sz[83]={},vals[83][135];
    void push(int x,int y){vals[x][sz[x]++]=y;}
    int loss(int n){
        int s=0;
        for(int x=0;x<n;x++)if(sz[x]>1){
            auto a=vals[x];int h=0;
            for(int i=0;i<sz[x];i++){
                int k=1;
                for(int j=i+1;j<sz[x];j++)k+=a[i]==a[j];
                h=max(h,k);
            }
            s+=sz[x]-h;
        }
        return s;
    }
};
pair<int,int> check(const int*z,const int*v,const V&y){
    Lists l,b;
    for(int i=int(y.size())-1;i>=0;i--){
        l.push(y[i],z[i]);
        if(z[i]<8)b.push(v[i],y[i]);
    }
    return {b.loss(16),l.loss(83)};
}
V vowels(const V&z){
    V v;
    for(int x:z)v.push_back(x<8?x+8*int(!v.empty()&&v.back()==x):99);
    return v;
}
V flat(int r){
    V z;
    for(auto &w:book[r])z.insert(z.end(),w.begin(),w.end());
    return z;
}
void tests(){
    ifstream f(D+"plants");
    for(int t=0;t<48;t++){
        int m,r,a,l,j;f>>m>>r>>a>>l>>j;
        V y(l),d(l),z=flat(r),v=vowels(z);
        for(int &x:y)f>>x;
        for(int &x:d)f>>x;
        assert(maxbound(z,a,l)>=uniqueN(y));
        for(auto &q:{y,d}){
            auto val=defects(z.data()+a,v.data()+a,q);
            assert(val==check(z.data()+a,v.data()+a,q));
            if(q==y)assert(val==make_pair(0,0));
        }
    }
    for(int k=0;k<4096;k++){
        V y,z;
        for(int j=0;j<6;j++){
            y.push_back(k>>j&1);z.push_back(k>>(6+j)&1?8:0);
        }
        auto v=vowels(z);
        int b=6,g=6;
        for(int mask=0;mask<64;mask++){
            bool vb=true,vg=true;
            for(int i=0;i<6;i++)if(mask>>i&1)for(int j=0;j<i;j++)if(mask>>j&1){
                if(v[i]<16&&v[i]==v[j]&&y[i]!=y[j])vb=false;
                if(y[i]==y[j]&&z[i]!=z[j])vg=false;
            }
            if(vb)b=min(b,6-__builtin_popcount(mask));
            if(vg)g=min(g,6-__builtin_popcount(mask));
        }
        assert(make_pair(b,g)==defects(z.data(),v.data(),y));
    }
}
int main(){
    load();tests();
    ofstream out(O+"bounds.tsv");
    out<<"panel max_types enough min_vowels v_runo v_start v_zero min_glyphs g_runo g_start g_zero\n";
    for(int p=0;p<9;p++){
        auto &y=wire[0][p];int n=y.size(),ng=uniqueN(y);
        int top=0,ok=0,b=999,g=999,br=-1,ba=-1,gr=-1,ga=-1,bz=0,gz=0;
        for(int r=0;r<50;r++){
            V z=flat(r),v=vowels(z); Count c;
            for(int i=0;i<n;i++)c.change(z,i,1);
            for(int a=0;;a++){
                if(a)c.change(z,a-1,-1),c.change(z,a+n-1,1);
                assert(c.sum==maxbound(z,a,n));
                top=max(top,c.sum);ok+=c.sum>=ng;
                auto u=defects(z.data()+a,v.data()+a,y);
                assert(u==check(z.data()+a,v.data()+a,y));
                if(u.first<b)b=u.first,br=r+1,ba=a;
                if(u.second<g)g=u.second,gr=r+1,ga=a;
                bz+=!u.first;gz+=!u.second;
                if(a+n==int(z.size()))break;
            }
        }
        out<<p<<' '<<top<<' '<<ok<<' '<<b<<' '<<br<<' '<<ba<<' '<<bz<<' '<<g<<' '<<gr<<' '<<ga<<' '<<gz<<endl;
    }
    cout<<elapsed()<<endl;
}
