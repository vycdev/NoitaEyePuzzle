// Aggregate properties only. No parameters, offsets, ranks or witnesses returned.
#define MIX
#include "sweep.cpp"
#include <vector>
#include <algorithm>
#include <string>

const Bits limit=(Bits(1)<<83)-1;
using Domains=array<Bits,135>;
using Values=array<vector<int>,135>;
struct Result {
    array<int,135> sizes={};
    int punct=0,other=0;
    array<int,3> styles={};
    array<int,36> periods={};
    bool operator==(const Result& z)const{
        return sizes==z.sizes && punct==z.punct && other==z.other &&
               styles==z.styles && periods==z.periods;
    }
};
bool in(int h,int v){return (mask[h][1][0]>>v)&1;}
vector<int> unpack(Bits x){
    vector<int> out;
    for(int i=0;i<83;i++)if((x>>i)&1)out.push_back(i);
    return out;
}
Packet original(){
    Packet c={};
    for(int j=0;j<9;j++)for(int t=0;t<length[j];t++)cin>>c[j][t];
    assert(cin);
    return c;
}
Packet subtract(Packet x){
    for(int j=0;j<9;j++)if(j!=4)for(int t=0;t<length[j];t++)x[j][t]=mod(x[j][t]-x[4][t]);
    x[4].fill(0);
    // Use the unmodified reference for all panels.
    return x;
}
Bits role(const Packet &x,int k,int z,int start,int stop){
    Bits y=0;
    for(int j=0;j<9;j++)if(k<length[j]){
        int v=(x[j][k]+z)%83;
        if(start<=v&&v<stop)y|=Bits(1)<<j;
    }
    return y;
}
Bits rotate(Bits m,int j){
    j=mod(j);
    return ((m<<j)|(m>>(83-j)))&limit;
}
array<int,36> phase(const Domains& f){
    array<int,36> ok={};
    for(int p=1;p<=36;p++){
        Domains z;
        z.fill(limit);
        for(int k=99;k<135;k++)z[k%p]&=f[k];
        ok[p-1]=all_of(z.begin(),z.begin()+p,[](Bits x){return x!=0;});
    }
    return ok;
}
bool style(const Packet &x,const Values& offsets,int which){
    vector<int> alive=offsets[66];
    for(int k=67;k<135;k++){
        vector<int> after;
        for(int z:offsets[k]){
            Bits spaces=role(x,k,z,29,30),upper=role(x,k,z,0,29);
            for(int w:alive){
                if((which&1) && (spaces&role(x,k-1,w,29,30)))continue;
                if((which&2) && (upper&role(x,k-1,w,68,83)))continue;
                after.push_back(z);
                break;
            }
        }
        alive.swap(after);
    }
    return !alive.empty();
}
Result fast(const Packet& x,const Matrix &mat,int a,int b,int d,int e,int s){
    Result r;
    Packet h={};
    Values allowed;
    for(int k=66;k<135;k++){
        Bits valid=limit;
        for(int j=0;j<9;j++)if(k<length[j]){
            h[j][k]=j==4?0:s*mat.cols[k][j-(j>4)]%83;
            valid&=mask[2][1][h[j][k]];
        }
        assert(valid);
        allowed[k]=unpack(valid);
        r.sizes[k]=allowed[k].size();
        int pl=9,ot=9;
        for(int z:allowed[k]){
            int p=0,o=0;
            for(int j=0;j<9;j++)if(k<length[j]){
                int v=(h[j][k]+z)%83;
                p+=!in(1,v);
                o+=!in(0,v);
            }
            pl=min(pl,p);ot=min(ot,o);
        }
        r.punct+=pl;r.other+=ot;
    }
    for(int w=1;w<=3;w++)r.styles[w-1]=style(h,allowed,w);
    Domains f={};
    for(int k=99;k<135;k++){
        int residual=s*(x[4][k]-a*x[4][k-4]-b*x[4][k-33]);
        Bits m=0,n=0;
        for(int z:allowed[k])m|=Bits(1)<<mod(residual-z);
        for(int z:allowed[k-4])n|=rotate(m,-d*z);
        for(int z:allowed[k-33])f[k]|=rotate(n,-e*z);
    }
    r.periods=phase(f);
    return r;
}
Result explicit_check(const Packet& x,int a,int b,int d,int e,int s){
    // Use zero initial history and zero forcing for a particular solution.
    Packet h={};
    Values opts;
    Result r;
    for(int k=0;k<135;k++){
        for(int j=0;j<9;j++)if(k<length[j]){
            int w=s*x[j][k];
            if(k>=4)w-=s*a*x[j][k-4]+d*h[j][k-4];
            if(k>=33)w-=s*b*x[j][k-33]+e*h[j][k-33];
            h[j][k]=mod(w);
        }
        if(k<66)continue;
        int pl=10,ot=10;
        for(int z=0;z<83;z++){
            bool valid=true;
            int p=0,o=0;
            for(int j=8;j>=0;j--)if(k<length[j]){
                int v=(h[j][k]+z)%83;
                valid&=in(2,v);
                p+=v>=30&&v<68;
                o+=v>=30;
            }
            if(valid){
                opts[k].push_back(z);
                pl=min(pl,p);ot=min(ot,o);
            }
        }
        r.sizes[k]=opts[k].size();
        r.punct+=pl;r.other+=ot;
    }
    for(int w=1;w<4;w++){
        vector<int> good=opts[134];
        for(int k=133;k>=66;k--){
            vector<int> prev;
            for(int v:opts[k])for(int z:good){
                bool ok=true;
                for(int j=0;j<9;j++)if(k+1<length[j]){
                    int y=mod(h[j][k]+v),u=mod(h[j][k+1]+z);
                    if(w!=2&&y==29&&u==29)ok=false;
                    if(w!=1&&y>=68&&u<29)ok=false;
                }
                if(ok){prev.push_back(v);break;}
            }
            good.swap(prev);
        }
        r.styles[w-1]=!good.empty();
    }
    bool possible[135][83]={};
    for(int t=99;t<135;t++)for(int i:opts[t])for(int j:opts[t-4])for(int k:opts[t-33])
        possible[t][mod(-i-d*j-e*k)]=true;
    for(int p=1;p<=36;p++){
        bool valid=true;
        for(int u=99;u<99+p;u++){
            bool any=false;
            for(int z=0;z<83;z++){
                bool all=true;
                for(int t=u;t<135;t+=p)all&=possible[t][z];
                any|=all;
            }
            valid&=any;
        }
        r.periods[p-1]=valid;
    }
    return r;
}
void toys(){
    Packet x={};
    Values z;
    for(int i=66;i<135;i++)z[i]={0};
    assert(style(x,z,3));
    z[66]={29};z[67]={29};
    assert(!style(x,z,1)&&style(x,z,2));
    z[66]={72};z[67]={4};
    assert(style(x,z,1)&&!style(x,z,2));
    Domains f;
    f.fill(1);
    auto ok=phase(f);
    for(int v:ok)assert(v);
    f[99]=2;
    ok=phase(f);
    for(int i=0;i<36;i++)assert(ok[i]==(i==35));
}
#ifdef PERIOD
#include "period.h"
#endif
int main(){
    build();toys();
    auto x=original();
#ifdef PERIOD
    positive();
#endif
    Matrix mat;
    for(int k=0;k<96;k++){
        int a,b,d,e,s;cin>>a>>b>>d>>e>>s;
        auto y=original();
        auto q=subtract(y);
        // Numerator on raw input before inverse denominator.
        for(int j=0;j<9;j++)for(int t=length[j]-1;t>=4;t--)
            q[j][t]=mod(q[j][t]-a*q[j][t-4]-(t>=33?b*q[j][t-33]:0));
        mat.generate(q,4,33,3,d,e);
        Result r=fast(y,mat,a,b,d,e,s);
        assert(r==explicit_check(y,a,b,d,e,s));
        assert(r.other==0&&r.punct==0&&r.styles[2]);
    }
    auto base=subtract(x);
    int count=0;
    Result sole;
    for(int d=82;d>=0;--d){
        for(int e=82;e>=0;--e){
            Packet y=base;
            for(int j=0;j<9;j++)for(int t=4;t<length[j];t++)
                y[j][t]=mod(y[j][t]-d*y[j][t-4]-(t>=33?e*y[j][t-33]:0));
            for(int b=0;b<83;b++)for(int a=0;a<83;a++){
                mat.generate(y,4,33,0,a,b);
                for(int s=1;s<=82;s++)if(mat.fits(66,135,s,2)){
                    count++;
#ifdef PERIOD
                    details(x,mat,a,b,d,e,s);
#endif
                    sole=fast(x,mat,a,b,d,e,s);
                    assert(sole==explicit_check(x,a,b,d,e,s));
                }
            }
        }
        if(d%10==0)cerr<<"blocks processed "<<83-d<<endl;
    }
    assert(count==1);
    sort(sole.sizes.begin()+66,sole.sizes.end());
    for(int k=66;k<135;k++)cout<<sole.sizes[k]<<' ';
    cout<<sole.punct<<' '<<sole.other<<' ';
    for(auto v:sole.styles)cout<<v<<' ';
    for(auto v:sole.periods)cout<<v<<' ';
    cout<<endl;
}
