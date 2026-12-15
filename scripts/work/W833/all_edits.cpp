// Follow-up 8. Input is a stream of practice contexts only.
// Output bins are (X4 if <=40, else 41), split by rank return.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <ctime>
using namespace std;
using Byte=unsigned char;
using Pair=array<Byte,2>;
using Hist=array<array<int,42>,2>;

struct Case {
    Byte type,clock,k,A,prev,measured;
    Byte deck[83],ref[66],z[66],x[66],options[30],sample[4];
    Byte key[6],inv[4];
};
static Byte Q[6][66][82];
inline int mod(int a){return (a%82+82)%82;}
inline int rank2(Pair p){return p[0]*82+p[1];}
inline Pair add(Pair a,Pair b){
    return {Byte((a[0]+b[0])%82),Byte((a[1]+b[1])%82)};
}
inline Pair mat(const Byte *m,int a,int b){
    return {Byte(mod(m[0]*a+m[1]*b)),Byte(mod(m[2]*a+m[3]*b))};
}
inline Pair undo(const Byte *key,int a,int b){
    int p=mod(a-key[0]*b);
    return {Byte(p),Byte(mod(b-key[1]*p))};
}
struct Diff {
    // At t=20 store the actual tail and top. Transform the original
    // unmasked ranks plus the change vector into clock ranks directly.
    Byte start[82],top,pos[83],y[46][82];
    Pair T[6724];
    void prepare(const Case& r){
        top=r.prev;
        copy(r.deck+1,r.deck+83,start);
        for(int i=0;i<83;i++) pos[r.deck[i]]=i;
        for(int j=0;j<20;j++){
            int u=Q[r.clock][j][r.z[j]];
            if(r.type){
                swap(top,start[u]);
                if(r.type==2) rotate(start,start+u+1,start+82);
            }else top=r.deck[u+(u>=pos[top])];
            assert(top==r.ref[j]);
        }
        for(int j=0;j<46;j++) for(int i=0;i<82;i++)
            y[j][i]=Q[r.clock][20+j][(i+r.z[20+j])%82];
        for(int i=0;i<6724;i++){
            int u=i/82,v=i%82;
            int a=-r.key[2]*u-r.key[3]*v;
            int b=-r.key[4]*u-r.key[5]*v;
            T[i]=mat(r.inv,a,b);
        }
    }
    template<int K>
    inline void run(const Case& r,Pair a,Pair b,Hist& hist)const{
        Pair d=add(T[rank2(a)],b);
        bool gone=rank2(T[rank2(T[rank2(d)])])==0;
        if(!K && !gone){hist[0][41]++;return;}
        Byte tail[82];
        if(K) copy(start,start+82,tail);
        int prev=top,shift=0,last=-1,first=-1;
        Pair step=a;
        for(int t=0;t<46;t+=2){
            for(int j=t;j<t+2;j++){
                int u=y[j][step[j-t]];
                if(K){
                    int slot=(u+shift)%82;
                    int g=tail[slot];
                    tail[slot]=prev;
                    prev=g;
                    if(K==2) shift=(slot+1)%82;
                }else prev=r.deck[u+(u>=pos[prev])];
                if(prev!=r.ref[20+j]){
                    if(first<0) first=j;
                    last=j;
                }else if(last>=0 && j-last==4){
                    int n=last-first+1;
                    hist[gone][min(n,41)]++;
                    return;
                }
            }
            step=t?T[rank2(step)]:d;
        }
        hist[gone][41]++;
    }
    inline Pair input(const Case& r,int j,int a,int b)const{
        return mat(r.inv,a-r.x[j],b-r.x[j+1]);
    }
};

struct Absolute {
    // Compute rank pairs in absolute coordinates with inverse shears.
    // Label each initial slot by its position, and keep the unrotated
    // tail. In U1 the slot hit is the cumulative sum of physical ranks.
    Pair next[6724],plain[23];
    Byte before[83],wanted[66],unbarred[83][82],initial;
    int total;
    void prepare(const Case& r){
        Byte address[83];
        for(int i=0;i<83;i++) address[r.deck[i]]=i;
        for(int j=0;j<66;j++) wanted[j]=address[r.ref[j]];
        for(int i=0;i<83;i++) before[i]=i;
        initial=address[r.prev];
        total=0;
        if(r.type){
            assert(initial==0);
            for(int t=0;t<20;t++){
                int rank=Q[r.clock][t][r.z[t]]+1;
                total=r.type==1?rank:total+rank;
                int index=1+(total-1)%82;
                swap(before[0],before[index]);
                assert(before[0]==wanted[t]);
            }
        }else{
            for(int i=0;i<83;i++) for(int j=0;j<82;j++)
                unbarred[i][j]=j<i?j:j+1;
            initial=wanted[19];
        }
        for(int i=0;i<6724;i++){
            Pair f=mat(r.key+2,i/82,i%82);
            next[i]=undo(r.key,-f[0],-f[1]);
        }
        for(int t=20;t<66;t+=2) plain[t/2-10]=undo(r.key,r.x[t],r.x[t+1]);
    }
    template<int K>
    inline void run(const Case& r,Pair p,Pair q,Hist& hist)const{
        auto &perm=Q[r.clock];
        Pair a=add(p,next[82*r.z[18]+r.z[19]]);
        Pair b=add(q,next[rank2(a)]);
        Pair c=add(plain[2],next[rank2(b)]);
        Pair d=add(plain[3],next[rank2(c)]);
        bool back=d[0]==r.z[26] && d[1]==r.z[27];
        if(!K && !back){hist[0][41]++;return;}
        Byte slot[83];
        if(K) copy(before,before+83,slot);
        int sum=total,prev=initial,streak=0;
        int first=21;
        Pair at=a;
        for(int j=0;j<23;j++){
            if(j==1) at=b;
            if(j>1) at=add(plain[j],next[rank2(at)]);
            for(int i=0;i<2;i++){
                int t=20+2*j+i;
                int code=perm[t][at[i]];
                if(K){
                    int rank=code+1;
                    sum=K==1?rank:sum+rank;
                    int index=(sum-1)%82+1;
                    swap(slot[index],slot[0]);
                    prev=slot[0];
                }else prev=unbarred[prev][code];
                bool same=prev==wanted[t];
                if(t==20 && !same) first=20;
                streak=same?streak+1:0;
                if(streak==4){
                    hist[back][min(41,t-3-first)]++;
                    return;
                }
            }
        }
        hist[back][41]++;
    }
    inline Pair input(const Case& r,int,int a,int b)const{return undo(r.key,a,b);}
};

template<class Method,int K>
Hist sweep(const Case& r){
    Method f;
    f.prepare(r);
    vector<Pair> bank[2];
    for(int j=0;j<4;j+=2){
        for(int a=0;a<(j<r.k?r.A:1);a++){
            int x=j<r.k?r.options[a]:r.x[20+j];
            if(j<r.k && x==r.x[20+j]) continue;
            for(int b=0;b<(j+1<r.k?r.A:1);b++){
                int y=j+1<r.k?r.options[b]:r.x[21+j];
                if(j+1<r.k && y==r.x[21+j]) continue;
                bank[j/2].push_back(f.input(r,20+j,x,y));
            }
        }
    }
    Hist test{},hist{};
    f.template run<K>(r,f.input(r,20,r.sample[0],r.sample[1]),
                      f.input(r,22,r.sample[2],r.sample[3]),test);
    assert(test[0][r.measured]+test[1][r.measured]==1);
    for(auto p:bank[0]) for(auto q:bank[1]) f.template run<K>(r,p,q,hist);
    return hist;
}

template<class T>
Hist dispatch(const Case& r){
    switch(r.type){
        case 0:return sweep<T,0>(r);
        case 1:return sweep<T,1>(r);
        default:assert(r.type==2);return sweep<T,2>(r);
    }
}
int main(int argc,char**argv){
    if(fread(Q,1,sizeof Q,stdin)!=sizeof Q) return 1;
    Case r;
    while(fread(&r,1,sizeof r,stdin)==sizeof r){
        auto h=argc>1 && argv[1][0]=='B'?dispatch<Absolute>(r):dispatch<Diff>(r);
        assert(h[0][0]==0 && h[1][0]==0);
        if(fwrite(&h,1,sizeof h,stdout)!=sizeof h) return 2;
    }
}
