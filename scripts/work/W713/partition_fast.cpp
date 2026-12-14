// L=8 ternary grouping uses the same homogeneous tests as partition.cpp.
// Batch-restrict original forms at depth 3, then again at depth 4.
#include "partition.cpp"
#include <cstring>
struct Fast:Groups<3>{
    using G=Groups<3>;
    using G::G;
    // R(v) = v + sum v_i (R(e_i)-e_i) over pivot indices. Group
    // contributions by aligned four-bit blocks. Index by both planes.
    struct Bucket{
        int pos;
        U bits;
        F contrib[256];
        void add(F c, int idx){
            int k=idx-pos;
            unsigned old=bits>>pos;
            unsigned subset=old|(old<<4);
            unsigned value=subset;
            do{
                if(!(value&(value>>4))){
                    contrib[value|(1u<<k)]=contrib[value]+c;
                    contrib[value|(16u<<k)]=contrib[value]-c;
                }
                if(value==0)break;
                value=(value-1)&subset;
            }while(true);
            bits|=U(1)<<idx;
        }
    };
    void project(E &a,F (*src)[9],F (*dest)[9]){
        // Initialize only the used blocks.
        int n=0;
        U todo=a.domain^a.live;
        memcpy(dest,src,sizeof(row));
        while(todo){
            int i=__builtin_ctzll(todo)&~3;
            Bucket *v=&cache[n++];
            v->bits=0;v->pos=i;v->contrib[0]={};
            U b=todo&(U(15)<<i);todo^=b;
            while(b){
                int j=__builtin_ctzll(b);
                F unit{U(1)<<j,0};
                v->add(a.reduce(unit)-unit,j);
                b&=b-1;
            }
        }
        for(int p=0;p<m;p++)for(int j=0;j<=L;j++){
            F z=src[p][j],sum=z;
            for(int k=0;k<n;k++){
                const auto &v=cache[k];
                unsigned id=((z.x&v.bits)>>v.pos)|(((z.y&v.bits)>>v.pos)<<4);
                sum=sum+v.contrib[id];
            }
            dest[p][j]=sum;
        }
    }
    Bucket cache[16];
    F old[82][9],mid[82][9];
    bool visit(E &e,int start,Mask excluded,int level){
        timecheck();
        if(!e.live)return false;
        if(level==3){
            project(e,old,mid);
            E small(e.live);
            for(int i=start;i<m;i++){
                timecheck();
                spare[3]=i;
                for(int j=1;j<=L;j++)small.add(mid[i][j]);
                F total;
                for(int v:spare)total=total+mid[v][0];
                small.add(total);
                if(small.live){
                    project(small,mid,row);
                    E inner(small.live);
                    spaces++;
                    if(partners(inner,excluded|flag(i),0,row,{},8))return true;
                }
                small.revert(0);
            }
            return false;
        }
        int base=e.n;
        for(int i=start;i<=m-4+level;i++){
            spare[level]=i;
            for(int j=1;j<=L;j++)e.add(old[i][j]);
            if(visit(e,i+1,excluded|flag(i),level+1))return true;
            e.revert(base);
        }
        return false;
    }
    int solve_fast(){
        E e((U(1)<<d)-1);
        memcpy(old,row,sizeof(row));
        try{return visit(e,0,0,0);}
        catch(Timeout&){return -1;}
    }
};
extern "C" int fast3(int q,int m,int l,int d,const uint8_t* x,double sec,U *out){
    assert(q==3);
    Fast g(m,l,d,x,sec);
    int z=g.solve_fast();
    out[0]=g.ticks;out[1]=g.spaces;out[2]=g.lines;
    return z;
}
