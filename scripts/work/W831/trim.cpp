// For each of three maps record the maximal intervals with a bijection.
// Mark their products. Downward closure decides every triple of subwindows.
#include "errors.cpp"
#include <array>
namespace trim {
using namespace repair;
using I=uint32_t;
struct Axis {
    int length=0,n=0;
    int index[24][24];
    struct Ends {int a,b;};
    Ends options[300];
    vector<int> smaller[300],larger[300];
    void make(int m){
        length=m;
        for(int size=m;size>=1;--size)for(int a=0;a+size<=m;a++){
            int b=a+size-1;
            index[a][b]=n;options[n++]={a,b};
        }
        for(int i=0;i<n;++i){
            auto [a,b]=options[i];
            if(b>a)for(int j:{index[a+1][b],index[a][b-1]}){
                assert(j>i);
                smaller[i].push_back(j);larger[j].push_back(i);
            }
        }
    }
};
static Axis axes[3];
static vector<I> cube;
static vector<I> frontier;
static L histogram[64]={};
static int at(int a,int b,int c){return (a*axes[1].n+b)*axes[2].n+c;}

template<typename Base> struct Cover final: Base {
    using Base::step;using Base::path;using Base::z;using Base::h;
    const U *ranges;
    I stamp;
    int get(int p,int t)const{return z[(p*h+t)*16+t-path[t]];}
    int intervals(int k,int *out){
        auto v=ranges+5*k;
        int n=v[4],m=0;
        U a[83]={},b[83]={};
        auto &axis=axes[k];
        if constexpr(is_same_v<Base,Forward>){
            int left=0;
            for(int j=0;j<n;++j){
                int x=get(v[0],v[1]+j),y=get(v[2],v[3]+j);
                if(a[x]!=b[y] && max(a[x],b[y])>left){
                    out[m++]=axis.index[left][j-1];left=max(a[x],b[y]);
                }
                a[x]=b[y]=j+1;
            }
            out[m++]=axis.index[left][n-1];
        }else{
            int end=n;
            for(int j=n-1;j>=0;--j){
                int x=get(v[0],v[1]+j),y=get(v[2],v[3]+j);
                if(a[x]!=b[y]){
                    int k0=min(a[x]?a[x]:99,b[y]?b[y]:99)-1;
                    if(k0<end){
                        out[m++]=axis.index[j+1][end-1];
                        end=k0;
                    }
                }
                a[x]=b[y]=j+1;
            }
            out[m++]=axis.index[0][end-1];
        }
        return m;
    }
    void evaluate(L mult) override{
        Base::legal+=mult;
        int x[24],y[24],z0[24];
        int m=intervals(0,x),n=intervals(1,y),p=intervals(2,z0);
        I code=0;
        for(int i=0;i<m;i++)for(int j=0;j<n;j++){
            auto ptr=&cube[at(x[i],y[j],0)];
            for(int k=0;k<p;k++)if(!ptr[z0[k]]){
                if(!code){
                    for(int t=5;t>=0;t--)code=16*code+max(0,step[t]-1);
                    assert(code);
                    code|=stamp<<24;
                }
                ptr[z0[k]]=code;
            }
        }
    }
};
static void down(){
    // Enumeration is topological along all three axes. For the reverse
    // search the interval calculation also reverses direction.
    for(int i=0;i<axes[0].n;i++)for(int j=0;j<axes[1].n;j++)for(int k=0;k<axes[2].n;k++){
        int id=at(i,j,k);
        if(cube[id]){
            bool maximal=true;
            for(int m:axes[0].larger[i])if(cube[at(m,j,k)])maximal=false;
            for(int m:axes[1].larger[j])if(cube[at(i,m,k)])maximal=false;
            for(int m:axes[2].larger[k])if(cube[at(i,j,m)])maximal=false;
            if(maximal)frontier.push_back(id);
            for(int m:axes[0].smaller[i])cube[at(m,j,k)]=cube[id];
            for(int m:axes[1].smaller[j])cube[at(i,m,k)]=cube[id];
            for(int m:axes[2].smaller[k])cube[at(i,j,m)]=cube[id];
        }
    }
    for(int i=0;i<axes[0].n;i++)for(int j=0;j<axes[1].n;j++)for(int k=0;k<axes[2].n;k++){
        int id=at(i,j,k);
        if(cube[id])continue;
        auto a=axes[0].options[i],b=axes[1].options[j],c=axes[2].options[k];
        ++histogram[3+a.b-a.a+b.b-b.a+c.b-c.a];
        bool minimal=true;
        for(int m:axes[0].smaller[i])if(!cube[at(m,j,k)])minimal=false;
        for(int m:axes[1].smaller[j])if(!cube[at(i,m,k)])minimal=false;
        for(int m:axes[2].smaller[k])if(!cube[at(i,j,m)])minimal=false;
        if(minimal)frontier.push_back(id);
    }
}
}
extern "C" int prepare_trim(const uint8_t* spans){
    using namespace trim;
    for(int i=0;i<3;i++){axes[i]=Axis{};axes[i].make(spans[5*i+4]);}
    cube.assign(axes[0].n*axes[1].n*axes[2].n,0);
    frontier.clear();
    fill_n(histogram,64,0);
    return int(cube.size());
}
extern "C" int trim_search(int rev,int h,const uint8_t* data,const uint8_t* edges,const uint8_t* bins,int q,
                  const uint8_t* spans,int key,double seconds){
    using namespace trim;
    L ways=1;for(int i=0;i<q;i++)ways*=15;
    try{
        if(!rev){
            Cover<Forward> f;
            f.init(h,data,bins,0,nullptr,0,0,seconds);
            f.ranges=spans;f.stamp=key;
            for(int s=0;s<h;s++)for(int k=2;k<=16;k++)
                if(edges[s*(h+1)+min(h,s+k)])f.choices[s]|=1<<k;
            f.run(0,ways);
            return int(f.legal);
        }
        Cover<Backward> b;
        b.init(h,data,bins,0,nullptr,1,0,seconds);
        b.ranges=spans;b.stamp=key;
        for(int s=0;s<h;s++)for(int k=2;k<=16;k++)
            b.seam[s][k]=edges[s*(h+1)+min(h,s+k)];
        b.go(0,ways);
        return int(b.legal);
    }catch(int){return -1;}
}
extern "C" int finish_trim(uint64_t *counts,uint8_t* status){
    using namespace trim;
    down();copy_n(histogram,64,counts);
    for(auto x:cube)*status++=bool(x);
    return int(frontier.size());
}
extern "C" void show_frontier(uint32_t* out){
    using namespace trim;
    for(I id:frontier){
        *out++=cube[id];
        int a=id/(axes[1].n*axes[2].n),b=id/axes[2].n%axes[1].n,c=id%axes[2].n;
        for(auto pair:{axes[0].options[a],axes[1].options[b],axes[2].options[c]}){
            *out++=pair.a;*out++=pair.b;
        }
    }
}
