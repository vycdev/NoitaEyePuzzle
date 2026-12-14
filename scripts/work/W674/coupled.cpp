// Simultaneously walk the two static placement masks. Compile as one TU.
#define COUPLED
#include "position.cpp"
#include <array>
constexpr double scale=4.656612875e-10;
U bump(U s){ U t=advance(s); return t?t:P; }
struct Cursor{
    int slot=0,tries=0;
    int accept(bool yes){
        if(slot==5) return -1;
        if(++tries==1000 || yes){
            tries=0;
            ++slot;
            if(yes) return slot-1;
        }
        return -1;
    }
};
int main(){
    std::array<int,3360> grid;
    for(auto &g:grid)std::cin>>g;
    std::array<uint8_t,65536> filter{};
    std::unordered_map<U,int> raw;
    U n;std::cin>>n;
    for(U i=0;i<n;++i){U g;std::cin>>g;filter[g>>16]=1;raw[g]=1;}
    W lo,hi;
    while(std::cin>>lo>>hi){
        auto start=std::chrono::steady_clock::now();
        W calls=0,tests=0,attempts=0,invalid=0;
        W seen[2][9]={};
        for(W w=lo;w<hi;++w){
            U initial=U(w)^0x0e4bc7e0;
            U s=bump(initial>=P?initial/2:initial);
            Cursor older,now;
            do {
                ++attempts;
                s=bump(s);int i=int((double(s)*scale)*70.);
                s=bump(s);int j=int((double(s)*scale)*48.);
                int cell=grid[70*j+i];
                int a=older.accept(cell&1),b=now.accept(cell&2);
                if(a<0 && b<0)continue;
                int y=512*j-7104;
                for(int side=0;side<2;side++){
                    int m0=a<0?-1:2*a+side, m1=b<0?-1:2*b+side;
                    if(m0>8)m0=-1;
                    if(m1>8)m1=-1;
                    if(m0<0 && m1<0) continue;
                    int x=(side?-53760:17920)+512*i+48;
                    U g=hashxy(U(w),x,y);
                    ++calls;
                    if(m0>=0){++tests;++seen[0][m0];}
                    if(m1>=0){++tests;++seen[1][m1];}
                    if(hi-lo==1 || (filter[g>>16] && raw.count(g))){
                        std::cout<<"match "<<w<<" "<<x<<" "<<y<<" "<<m0<<" "<<m1<<" "<<g<<"\n";
                    }
                }
            } while(older.slot<5 || now.slot<5);
        }
        for(auto &group:seen)for(auto num:group)invalid+=hi-lo-num;
        auto seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        std::cout<<"done "<<lo<<" "<<hi<<" "<<attempts<<" "<<calls<<" "<<tests<<" "<<invalid<<" "<<seconds<<"\n"<<std::flush;
    }
}
