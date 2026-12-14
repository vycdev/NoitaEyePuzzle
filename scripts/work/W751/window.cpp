// Index repeated probes without re-encoding the word starts. The A scan
// uses base-32 arithmetic, B uses two parallel bit sets as in index.cpp.
#include "packed.cpp"
#include "index.cpp"
#include <array>
struct Window {
    int route, n, slots;
    vector<int> first, chain;
    vector<L> table,hashes,sums;
    array<vector<L>,40> lane;
    array<vector<Digit>,40> masks;
    vector<Digit> total;
    Window(int r,const uint8_t* t,const int* offsets,int count):route(r),n(count){
        slots=1;
        while(slots<2*n) slots*=2;
        if(!route){
            for(auto& col:lane) col.resize(n);
            table.resize(slots);
            sums.resize(n);
        } else {
            for(auto& col:masks) col.resize(n);
            first.resize(slots);
            chain.resize(n);
            total.resize(n);
        }
        hashes.resize(n);
        for(int i=0;i<n;i++) for(int j=0;j<20;j++) {
            const uint8_t* p=t+3*offsets[i]+12*j;
            if(!route) {
                L a=0,b=0;
                for(int k=0;k<12;k++) {
                    L d=p[k];
                    a|=d<<(5*k);
                    b|=((3-d)%3)<<(5*k);
                }
                lane[j][i]=a; lane[20+j][i]=b;
            } else {
                masks[j][i]=pack(p);
                masks[20+j][i]=masks[j][i].neg();
            }
        }
    }
    void project(const uint8_t* rel,int round){
        int columns[20], count=0;
        for(int j=0;j<20;j++) if(rel[j]) columns[count++]=j+20*(rel[j]-1);
        if(!route){
            fill(sums.begin(),sums.end(),0);
            for(int j=0;j<count;j++){
                auto& add=lane[columns[j]];
                for(int i=0;i<n;i++) sums[i]+=add[i];
                if(j==13) for(int i=0;i<n;i++) sums[i]=mod3(sums[i]);
            }
            for(int i=0;i<n;i++)
                hashes[i]=mix((round?hashes[i]:0)+mod3(sums[i])+0x9e3779b97f4a7c15ULL);
        } else {
            fill(total.begin(),total.end(),Digit{0,0});
            for(int j=0;j<count;j++){
                auto& add=masks[columns[j]];
                for(int i=0;i<n;i++) total[i]=total[i].plus(add[i]);
            }
            for(int i=0;i<n;i++) hashes[i]=(round?(hashes[i]<<24):0)|(total[i].a<<12)|total[i].b;
        }
    }
    bool possible(int i,int h,U required){
        while(required){
            int j=__builtin_ctz(required);
            required&=required-1;
            if(!route){
                if(lane[j][i]==lane[j][h]) return false;
            } else {
                auto a=masks[j][i],b=masks[j][h];
                if(a.a==b.a && a.b==b.b) return false;
            }
        }
        return true;
    }
    int search(const uint8_t* probes,U required,int* output,int cap,int* raw){
        project(probes,0);
        project(probes+20,1);
        int found=0;
        *raw=0;
        auto visit=[&](int i,int j){
            if(++*raw>cap) return false;
            if(possible(i,j,required)) {
                output[2*found]=j;
                output[2*found+1]=i;
                found++;
            }
            return true;
        };
        if(!route){
            fill(table.begin(),table.end(),0);
            constexpr L mask=(1<<21)-1;
            for(int i=0;i<n;i++) {
                L k=hashes[i]&~mask;
                int j=hashes[i]&(slots-1);
                while(table[j]){
                    if((table[j]&~mask)==k && !visit(i,int(table[j]&mask)-1)) return -1;
                    j=(j+1)&(slots-1);
                }
                table[j]=k | (i+1);
            }
        } else {
            fill(first.begin(),first.end(),-1);
            int shift=64-__builtin_ctz(slots);
            for(int i=0;i<n;i++){
                U h=(hashes[i]*11400714819323198485ULL)>>shift;
                for(int j=first[h];j>=0;j=chain[j])
                    if(hashes[j]==hashes[i] && !visit(i,j)) return -1;
                chain[i]=first[h];first[h]=i;
            }
        }
        return found;
    }
};
extern "C" Window* make(int route,const uint8_t* t,const int* offsets,int n){
    return new Window(route,t,offsets,n);
}
extern "C" int join_pairs(Window* w,const uint8_t* probes,U required,int* output,int cap,int* raw){
    return w->search(probes,required,output,cap,raw);
}
extern "C" void drop(Window* w){ delete w; }
