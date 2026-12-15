// Follow-up 6. Keep the three ranges and remove the restriction on the cuts.
#include <array>
#include <vector>
#include <cstdio>
#include <cstring>
#include <iostream>
#include "flex.cpp"
using Byte=unsigned char;
using Mask=uint64_t;
struct Location { int panel, origin; const Byte* row; };
using Table=array<Mask,52>;
struct Relation {
    Table f[2]{},r[2]{};
    bool any[2]{};
};
int lengths[9],start[]={0,8,0},stop[]={51,51,43};
int ncut[]={52,44,44},cuts[3][52];
Byte rows[9][150];
vector<Location> locs[3];
bool audit;

// Direct path traversal from degree-one vertices, then the remaining cycles.
int distance2(const Byte* x,const Byte* y,int a,int b,int c,int d){
    int f[2][166]={};
    for(int t=a;t<b;t++) {
        f[0][x[t]]=84+y[t];f[0][83+y[t]]=x[t]+1;
    }
    for(int t=c;t<d;t++) {
        f[1][x[t]]=84+y[t];f[1][83+y[t]]=x[t]+1;
    }
    auto path=[&](int i,int col){
        int n=0;
        while(f[col][i]){
            int j=f[col][i]-1;
            f[col][i]=f[col][j]=0;
            col=1-col;
            i=j;
            ++n;
        }
        return n;
    };
    int total=0;
    for(int t=a;t<b;t++){
        for(int i:{int(x[t]),83+y[t]})
            if(f[0][i]&&!f[1][i]) total+=path(i,0)/2;
    }
    for(int t=c;t<d;t++){
        for(int i:{int(x[t]),83+y[t]})
            if(f[1][i]&&!f[0][i]) total+=path(i,1)/2;
    }
    for(int t=a;t<b;t++)
        if(f[0][x[t]]) total+=path(x[t],0)/2-1;
    return total;
}

void check2(const Byte* x,const Byte* y,int l,int h,int i,int j,const Byte* out){
    int first[52],repeat[52],cache[52][52];
    memset(cache,-1,sizeof(cache));
    first[h]=h;
    for(int a=h-1;a>=l;a--){
        first[a]=first[a+1];
        repeat[a]=-1;
        for(int b=a+1;b<h;b++)
            if((x[b]==x[a])!=(y[b]==y[a])) first[a]=min(first[a],b);
        for(int b=l;b<a;b++) if(x[b]==x[a] && y[b]==y[a]) repeat[a]=b;
    }
    auto test=[&](int a,int b){
        if(a==b && a!=-1) return 0;
        if(a<l || a>=h) a=h;
        if(b<l || b>=h) b=h;
        if(b<a) swap(a,b);
        int& res=cache[a][b];
        if(res>=0) return res;
        vector<pair<int,int>> parts;
        int s=l;
        for(int t:{a,b,h}){
            if(first[s]<t || (t<h && repeat[t]>=s)) return res=0;
            parts.emplace_back(s,t);
            if(t==h) break;
            s=t+1;
        }
        for(int z=0;z<int(parts.size());z++) for(int w=0;w<z;w++){
            auto [u,v]=parts[w];
            auto [g,k]=parts[z];
            if(u<v && g<k && first[u]<k && distance2(x,y,u,v,g,k)>2*(z-w)) return res=1;
        }
        return res=2;
    };
    for(int u=0;u<ncut[i];u++) for(int v=0;v<ncut[j];v++)
        assert(*out++==test(cuts[i][u],cuts[j][v]));
}

struct Grid {
    vector<Relation> cells;
    int stride;
    Relation& at(int p,int q){return cells[p*stride+q];}
    void build(int i,int j) {
        stride=locs[j].size();
        cells.resize(locs[i].size()*stride);
        int l=max(start[i],start[j]),h=min(stop[i],stop[j]);
        Byte flags[52*52];
        for(int p=0;p<int(locs[i].size());p++)
        for(int q=0;q<stride;q++){
            auto a=locs[i][p],b=locs[j][q];
            if(a.panel==b.panel || a.origin==b.origin) continue;
            Relation& z=at(p,q);
            pairs(a.row,b.row,l,h,cuts[i],ncut[i],cuts[j],ncut[j],flags);
            if(audit) check2(a.row,b.row,l,h,i,j,flags);
            const Byte* f=flags;
            for(int u=0;u<ncut[i];u++) for(int v=0;v<ncut[j];v++,f++)
                for(int s=0;s<*f;s++){
                    z.any[s]=true;
                    z.f[s][u]|=Mask(1)<<v;
                    if(audit) z.r[s][v]|=Mask(1)<<u;
                }
        }
    }
} ab,ac,bc;

using Counts=array<int,4>;
inline int bit(Mask m){return __builtin_ctzll(m);}
Counts join(const Table& a,const Table& b,const Table& c,int n) {
    Counts ret{};
    for(int i=0;i<n;i++) if(b[i])
        for(Mask bits=a[i];bits;bits&=bits-1){
            int j=bit(bits);
            int k=(i!=0)+(j!=0);
            Mask common=b[i]&c[j];
            ret[k]+=common&1;
            ret[k+1]+=__builtin_popcountll(common>>1);
        }
    return ret;
}
int main(int argc,char** argv){
    assert(argc==2);
    audit=atoi(argv[1]);
    for(int i=0;i<9;i++){
        int n=getchar();
        assert(n>50 && n<150);
        lengths[i]=n;
        assert(fread(rows[i],1,n,stdin)==size_t(n));
    }
    assert(getchar()==EOF);
    for(int i=0;i<3;i++){
        cuts[i][0]=-1;
        for(int j=1;j<ncut[i];j++) cuts[i][j]=start[i]+j-1;
        for(int p=0;p<9;p++) for(int t=50-start[i];t+stop[i]<=lengths[p];t++)
            locs[i].push_back({p,t,rows[p]+t});
    }
    ab.build(0,1);ac.build(0,2);bc.build(1,2);
    for(int p=0;p<int(locs[0].size());p++) for(int q=0;q<int(locs[1].size());q++){
        auto &x=ab.at(p,q);
        if(!x.any[0]) continue;
        for(int r=0;r<int(locs[2].size());r++){
            auto &y=ac.at(p,r),&z=bc.at(q,r);
            if(!y.any[0] || !z.any[0]) continue;
            for(int s=0;s<=1;s++){
                if(!x.any[s] || !y.any[s] || !z.any[s]) continue;
                Counts counts=join(x.f[s],y.f[s],z.f[s],ncut[0]);
                if(audit) assert(counts==join(z.r[s],y.r[s],x.r[s],ncut[2]));
                if(counts==Counts{}) continue;
                if(audit){
                    Table f=x.f[s],g=y.f[s],h=z.f[s];
                    auto central=[](int role,int t){return cuts[role][t]>=15 && cuts[role][t]<=42;};
                    for(int i=0;i<52;i++){
                        if(central(0,i)) f[i]=0;
                        if(i<44 && central(1,i)) h[i]=0;
                        for(int j=0;j<44;j++) if(central(2,j)) g[i]&=~(Mask(1)<<j);
                    }
                    Counts middle=join(f,g,h,52);
                    if(middle!=Counts{}){
                        auto a=locs[0][p],b=locs[1][q],c=locs[2][r];
                        printf("%d %d %d %d %d %d %d %d %d %d %d\n",s+2,a.panel,a.origin,b.panel,b.origin,c.panel,c.origin,
                               middle[0],middle[1],middle[2],middle[3]);
                    }
                }
                auto a=locs[0][p],b=locs[1][q],c=locs[2][r];
                printf("%d %d %d %d %d %d %d %d %d %d %d\n",s,a.panel,a.origin,b.panel,b.origin,c.panel,c.origin,
                       counts[0],counts[1],counts[2],counts[3]);
            }
        }
    }
}
