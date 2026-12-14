// Second route to W674. Sweep the high byte holding the entire position hash
// input pair fixed. No thresholds, seed-map arithmetic or LCG in this program.
#include <cstdint>
#include <cstdlib>
#include <cassert>
#include <iostream>
#include <unordered_set>
using word=uint32_t;
using wide=uint64_t;
struct Inputs {word e,f;};
Inputs coordinates(int x, int y, word low) {
    double u=x+int((low&4095)^0xe6f), v=y+int(((low>>12)&4095)^0x262);
    word e=int64_t(134217727.0*u);
    double tmp=3483.328*v+double(e);
    if((u>=-1 && u<=1)||v>=102400||v<=-102400) tmp=134217727.0;
    return {e,word(int64_t(tmp*v))};
}
template<int I> inline word rotatemix(word x,word y,word z){
    if constexpr(I==9) return z;
    else {
        constexpr int bits[]={-13,8,-13,-12,16,-5,-3,10,-15};
        constexpr int k=bits[I];
        word xnext=x-(y+z);
        if constexpr(k<0) xnext^=z>>(-k);
        else xnext^=z<<k;
        return rotatemix<I+1>(y,z,xnext);
    }
}
#ifndef TRIPLES
template<int N> wide scan(int tag,int x,int y,word nlow,word high,
        const std::unordered_set<word>& targets,const uint8_t* flags) {
    wide total=0;
    for(word k=0;k<nlow;k++){
        auto [e,f]=coordinates(x,y,k);
        word batch[N];
        for(int i=0;i<N;i++){
            word w=k+((high+i)<<24);
            word g=rotatemix<0>(e,f,w);
            batch[i]=g;
            total+=g;
        }
        for(int i=0;i<N;i++){
            word g=batch[i];
            if(flags[g&65535] && targets.count(g))
                std::cout<<"match "<<tag<<" "<<x<<" "<<y<<" "<<(k+((high+i)<<24))<<" "<<g<<"\n";
        }
    }
    return total;
}
int main(){
    std::unordered_set<word> targets;
    static uint8_t flags[65536]={};
    word n;std::cin>>n;
    for(word i=0;i<n;++i){word g; std::cin>>g;targets.insert(g);flags[g&65535]=1;}
    int tag,x,y; word nlow,high,num;
    while(std::cin>>tag>>x>>y>>nlow>>high>>num){
        assert(nlow<=16777216 && high+num<=256);
        wide sum=0;
        while(num>=16){
            sum+=scan<16>(tag,x,y,nlow,high,targets,flags);
            high+=16;num-=16;
        }
        while(num--) sum+=scan<1>(tag,x,y,nlow,high++,targets,flags);
        std::cout<<"row "<<tag<<" "<<x<<" "<<y<<" "<<sum<<"\n";
        if(nlow>=16777216) std::cout.flush();
    }
}
#endif
