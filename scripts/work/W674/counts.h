// Extra random targets. Use a dense bit on the high 21 bits and
// look up the full Jenkins word only on a positive.
#include <unordered_map>
struct CountFilter {
    std::array<wide,32768> flags{};
    std::unordered_multimap<word,std::pair<int,int>> accepted;
    void read(){
        word n;std::cin>>n;
        for(word i=0;i<n;++i){
            word g;int q,k;std::cin>>g>>q>>k;
            flags[g>>17]|=wide(1)<<((g>>11)&63);
            accepted.emplace(g,std::make_pair(q,k));
        }
    }
    inline void check(word g,word w,int x,int y,int o,int c){
        if(!((flags[g>>17]>>((g>>11)&63))&1))return;
        auto r=accepted.equal_range(g);
        for(auto it=r.first;it!=r.second;++it){
            auto [q,k]=it->second;
            int d=k-1-int(w%4);
            if(d>=0 && d<10)
                std::cout<<"hit "<<q<<" "<<w<<" "<<x<<" "<<y<<" "<<o<<" "<<c<<" "<<d<<"\n";
        }
    }
};
