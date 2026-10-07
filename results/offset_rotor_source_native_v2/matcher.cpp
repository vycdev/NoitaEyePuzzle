#include <algorithm>
#include <iostream>
#include <stdexcept>
#include <vector>

// pot[v]-pot[parent[v]], with distinct ciphertext and plaintext domains.
struct Potentials {
    int mod, parent[166], size[166], delta[166];
    Potentials(int m, int a): mod(m) {
        for(int v=0; v<m+a; ++v) { parent[v]=v; size[v]=1; delta[v]=0; }
    }
    int norm(int x) const { x%=mod; return x<0 ? x+mod : x; }
    int root(int v) {
        if(parent[v]==v) return v;
        int previous=parent[v];
        parent[v]=root(previous);
        delta[v]=norm(delta[v]+delta[previous]);
        return parent[v];
    }
    bool join(int a,int b,int difference) {
        int ra=root(a), rb=root(b);
        int shift=norm(difference-delta[a]+delta[b]);
        if(ra==rb) return shift==0;
        if(size[ra]<=size[rb]) { parent[ra]=rb; delta[ra]=shift; size[rb]+=size[ra]; }
        else { parent[rb]=ra; delta[rb]=norm(-shift); size[ra]+=size[rb]; }
        return true;
    }
};

int main() {
    std::ios::sync_with_stdio(false); std::cin.tie(nullptr);
    try {
        std::string magic; int cases;
        if(!(std::cin>>magic>>cases) || magic!="OFFSET_ROTOR_SOURCE_V1" || cases<1 || cases>10000)
            throw std::runtime_error("invalid header");
        std::cout<<"{\"cases\":[";
        for(int ci=0;ci<cases;++ci) {
            int mod, alphabet, width, text_size;
            if(!(std::cin>>mod>>alphabet>>width>>text_size) ||
               (mod!=5 && mod!=7 && mod!=83) || alphabet<1 || alphabet>mod ||
               width<1 || width>10000 || text_size<0 || text_size>10000000)
                throw std::runtime_error("invalid dimensions");
            std::vector<int> cipher(width),text(text_size);
            for(int &c:cipher) if(!(std::cin>>c) || c<0 || c>=mod) throw std::runtime_error("invalid cipher label");
            for(int &p:text) if(!(std::cin>>p) || p<0 || p>=alphabet) throw std::runtime_error("invalid plain label");
            std::vector<int> hits;
            long long cycles=0,collisions=0,eligible=std::max(0,text_size-width+1);
            std::vector<int> marks(2*166*83,0);
            int stamp=0;
            for(int off=0;off<eligible;++off) {
                Potentials uf(mod,alphabet);
                bool okay=true;
                for(int i=0;i<width;++i) if(!uf.join(cipher[i],mod+text[off+i],i%mod)) {okay=false;break;}
                if(!okay) {++cycles;continue;}
                ++stamp;
                for(int v=0;v<mod+alphabet;++v) {
                    int r=uf.root(v);
                    int slot=(v<mod ? 0 : 166*83)+r*83+uf.delta[v];
                    if(marks[slot]==stamp) {okay=false;break;}
                    marks[slot]=stamp;
                }
                if(!okay) ++collisions;
                else hits.push_back(off);
            }
            if(ci) std::cout<<",";
            std::cout<<"{\"index\":"<<ci<<",\"eligible_offsets\":"<<eligible
                     <<",\"cycle_rejections\":"<<cycles<<",\"collision_rejections\":"<<collisions
                     <<",\"survivor_count\":"<<hits.size()<<",\"survivor_offsets\":[";
            for(size_t i=0;i<hits.size();++i) {if(i)std::cout<<",";std::cout<<hits[i];}
            std::cout<<"]}";
        }
        std::cout<<"]}\n";
    } catch(const std::exception &error) {std::cerr<<error.what()<<"\n";return 2;}
}
