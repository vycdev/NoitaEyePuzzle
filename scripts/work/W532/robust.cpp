#include "common.hpp"
Data d;
using Bounds=array<int,10>;
// Count the largest m edge weights at each left vertex by layers.
Bounds omissions(const B* x,const B* y,int n){
    B mult[40][83]={},above[40][7]={};
    Bounds res={};
    for(int j=0;j<n;++j){
        int l=x[j],h=++mult[l][y[j]];
        assert(h<=6);
        ++above[l][h];
    }
    for(auto& row:above)for(int h=1;h<=6&&row[h];++h)
        for(int m=2;m<=9&&m<row[h];++m) res[m]+=row[h]-m;
    return res;
}
Bounds check_weights(const B* x,const B* y,int n){
    // Visit each sign as a group, sort incident weights on each letter.
    B links[83][6],deg[83]={},weights[40][83],num[40]={};
    for(int j=0;j<n;++j)links[y[j]][deg[y[j]]++]=x[j];
    for(int g=0;g<83;++g){
        auto a=links[g];
        sort(a,a+deg[g]);
        for(int j=0,k;j<deg[g];j=k){
            k=j+1;
            while(k<deg[g]&&a[k]==a[j])++k;
            weights[a[j]][num[a[j]]++]=k-j;
        }
    }
    Bounds res={};
    for(int l=0;l<40;++l)if(num[l]>2){
        sort(weights[l],weights[l]+num[l],greater<int>());
        for(int j=2;j<num[l];++j)
            for(int m=2;m<=min(j,9);++m)res[m]+=weights[l][j];
    }
    return res;
}
// Only the last same-letter and last same-sign positions need checking.
// An earlier contradiction still live in a clean segment would have
// already ended that segment on the more recent occurrence.
Pair pack(const B* x,const B* y,const int* pre,int n,int m){
    B lastL[9][40]={},lastG[9][83]={};
    int cell=0,gap=0,c=0,g=0;
    for(int j=0;j<n;++j){
        auto q=pre[j]%m;
        auto& i=lastL[q][x[j]];
        auto& h=lastG[q][y[j]];
        if(i!=h){
            int a=max(i,h)-1;
            if(a>=cell){++c;cell=j+1;}
            if(a>=gap){++g;gap=j;}
        }
        i=h=j+1;
    }
    return {c,g};
}
// Right-to-left stream. Compare all later visits until the nearest
// mismatch in the still-live region of either packing.
Pair reverse_pack(const B* x,const B* y,int n,const Book& k,char t,int m){
    int head[9]={},link[136],q=0,c=0,g=0,cell=n,gap=n;
    for(int i=n-1;i>=0;--i){
        if(k.step(x[i],t)&&++q==m)q=0;
        int j=head[q];
        link[i]=j;
        head[q]=i;
        while(j&&j<max(cell,gap)){
            if((x[i]==x[j])!=(y[i]==y[j])){
                if(j<cell){++c;cell=i;}
                if(j<gap){++g;gap=i+1;}
                break;
            }
            j=link[j];
        }
    }
    return {c,g};
}
void tiny(){
    Book k{};
    k.vowel[0]=1;
    for(int z=0;z<4096;++z){
        B x[6],y[6];
        for(int i=0;i<6;++i){x[i]=z>>i&1;y[i]=z>>(6+i)&1;}
        auto a=omissions(x,y,6);
        assert(a==check_weights(x,y,6));
        for(char t:string("VCA"))for(int m=2;m<=4;++m){
            int p[7]={};
            for(int i=0;i<6;++i)p[i+1]=p[i]+k.step(x[i],t);
            int c=6,g=6;
            for(int mask=0;mask<64;++mask){
                bool ok=true,okg=true;
                for(int j=1;j<6;++j)for(int i=0;i<j;++i)
                    if((p[j]-p[i])%m==0&&(x[i]==x[j])!=(y[i]==y[j])){
                        ok&=(mask&((2<<j)-(1<<i)))!=0;
                        okg&=(mask&((1<<j)-(1<<i)))!=0;
                    }
                if(ok)c=min(c,__builtin_popcount(mask));
                if(okg)g=min(g,__builtin_popcount(mask));
            }
            assert(pack(x,y,p,6,m)==Pair(c,g)&&reverse_pack(x,y,6,k,t,m)==Pair(c,g));
        }
    }
    for(int z=0;z<729;++z){
        B x[6]={0,0,0,0,1,1},y[6];
        int w=z;
        for(auto& v:y){v=w%3;w/=3;}
        auto a=omissions(x,y,6);
        assert(a==check_weights(x,y,6));
        int best=6;
        for(int mask=0;mask<64;++mask){
            int used[2]={};
            for(int i=0;i<6;++i)if(!(mask>>i&1))used[x[i]]|=1<<y[i];
            if(used[0]!=7&&used[1]!=7)best=min(best,__builtin_popcount(mask));
        }
        assert(a[2]==best);
    }
}
struct Minima {
    int value=999,count=0,run=0,pos=0;
    void add(int v,int r,int s){
        if(v<value){value=v;count=0;run=r+1;pos=s;}
        count+=v==value;
    }
    void emit(ostream& f)const{f<<","<<value<<","<<count<<","<<run<<","<<pos;}
};
int main(){
    elapsed();
    tiny();
    ofstream f(out+"robust.csv");
    f<<"lang,panel,t,m";
    for(auto s:{"partner","cell","gap","combined"})f<<","<<s<<","<<s<<"_ties,"<<s<<"_runo,"<<s<<"_start";
    f<<"\n";
    for(auto& k:d.books)for(int b=0;b<9;++b){
        int n=d.len[b];
        const auto y=d.wire[0][b].data();
        for(int g=0;g<83;++g)assert(count(y,y+n,g)<=6);
        Minima res[3][10][4];
        for(int r=0;r<50;++r){
            auto& z=k.runs[r];
            vector<int> p[3];
            for(int a=0;a<3;++a){
                p[a].push_back(0);
                for(auto l:z)p[a].push_back(p[a].back()+k.step(l,"VCA"[a]));
            }
            for(int s=0;s+n<=int(z.size());++s){
                auto x=z.data()+s;
                auto budget=omissions(x,y,n);
                assert(budget==check_weights(x,y,n));
                for(int a=0;a<3;++a)for(int m=2;m<=9;++m){
                    auto v=pack(x,y,p[a].data()+s,n,m);
                    assert(v==reverse_pack(x,y,n,k,"VCA"[a],m));
                    auto q=res[a][m];
                    q[0].add(budget[m],r,s);
                    q[1].add(v.first,r,s);
                    q[2].add(v.second,r,s);
                    q[3].add(max(v.first,budget[m]),r,s);
                }
            }
        }
        for(int a=0;a<3;++a)for(int m=2;m<=9;++m){
            f<<k.lang<<","<<b<<","<<"VCA"[a]<<","<<m;
            for(auto& result:res[a][m])result.emit(f);
            f<<endl;
        }
        cout<<k.lang<<" "<<b<<" "<<elapsed()<<endl;
    }
}
