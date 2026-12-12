#define PLACEMENT_LIBRARY
#include "placement.cpp"
using Types=array<int,9>;
struct Piece{
    int j,l;
    Row ord;
    vector<Row> blocks;
    vector<int> idx;
};
vector<Piece> prepare(const Packet& p,Key k){
    vector<Piece> parts;
    for(int j=0;j<9;j++)for(auto [l,h]:runs[j]){
        auto& row=p[j];
        while(l<h&&k[row[l]])l++;
        while(l<h&&k[row[h-1]])h--;
        Piece z={j,l,{},{},{}};
        for(int i=l;i<h;){
            if(!k[row[i]])z.ord.push_back(row[i++]);
            else{
                Row r;
                while(i<h&&k[row[i]])r.push_back(row[i++]);
                z.blocks.push_back(r);
            }
        }
        assert(adjacent_find(z.ord.begin(),z.ord.end())==z.ord.end());
        if(!z.blocks.empty()){
            z.idx.resize(z.ord.size()-1);
            iota(z.idx.begin(),z.idx.end(),0);
            parts.push_back(z);
        }
    }
    return parts;
}
void inject(Packet& q,vector<Piece>& parts){
    for(auto& z:parts){
        int which[136]={};
        for(size_t j=0;j<z.blocks.size();j++){
            uint64_t n=z.idx.size()-j,x,cut=-n%n;
            do{x=rnd();}while(x<cut);
            swap(z.idx[j],z.idx[j+x%n]);
            which[z.idx[j]]=j+1;
        }
        int pos=z.l;
        for(size_t j=0;j<z.ord.size();j++){
            q[z.j][pos++]=z.ord[j];
            if(which[j])for(auto x:z.blocks[which[j]-1])q[z.j][pos++]=x;
        }
    }
}
Types measure(const Packet& p,const Key& k){
    Types out={};
    uint16_t flags[83][83]={};
    for(int j=0;j<9;j++)for(auto [l,h]:runs[j]){
        auto& row=p[j];
        for(int i=l+1;i<h;i++){
            int u=row[i-1],v=row[i],z=3*(k[u]+k[v]);
            auto& w=flags[u][v];
            if(!w){
                w=1<<j;
                if(flags[v][u])out[z+1]++;
            }else{
                if(!(w&512))out[z]++;
                if(!(w&1024)&&!(w&(1<<j)))out[z+2]++,w|=1024;
                w|=512;
            }
        }
    }
    return out;
}
Types check(const Packet& p,const Key& k){
    uint16_t a[83*83]={};uint8_t b[83*83]={};
    int used[1027],m=0;
    for(int j=0;j<9;j++)for(auto [l,h]:runs[j])for(int i=h-1;i>l;i--){
        int z=p[j][i]*83+p[j][i-1];
        if(!b[z]++)used[m++]=z;
        a[z]|=1<<j;
    }
    Types t={};
    for(int i=0;i<m;i++){
        int z=used[i],x=z/83,y=z%83,l=3*(k[x]+k[y]);
        t[l]+=b[z]>1;t[l+1]+=x<y && b[y*83+x];t[l+2]+=__builtin_popcount(a[z])>1;
    }
    return t;
}
#ifndef BLOCK_LIBRARY
int main(){
    auto start=chrono::steady_clock::now();
    ifstream mask(path+"mask.txt"),input(path+"primary.bin",ios::binary);
    ofstream output(path+"blocks.txt");
    Packet p;
    for(int j=0;j<9;j++){
        int n;string bits;mask>>n>>bits;
        p[j].resize(n);
        for(int i=0;i<n;i++)if(bits[i]=='1'){
            if(bits[i-1]=='0')runs[j].push_back({i,i});
            runs[j].back().second++;
        }
    }
    for(int lang=0;lang<2;lang++){
        rnd.seed(525900+lang);
        vector<array<Types,3>> tab(10000);
        for(int i=0;i<96;i++){
            Key k;input.read((char*)k.data(),83);
            for(int j=0;j<3;j++){
                for(auto& row:p)input.read((char*)row.data(),row.size());
                assert(input);
                auto parts=prepare(p,k);
                auto spans=split(p,k);
                for(int law=0;law<2;law++){
                    auto q=p;
                    auto original=measure(p,k);
                    for(int t=0;t<5000;t++){
                        if(t){
                            if(law==0)inject(q,parts);
                            else place(q,spans);
                        }
                        auto h=measure(q,k);
                        assert(h==check(q,k));
                        if(!law)for(int u=6;u<9;u++)assert(h[u]==original[u]);
                        for(int u=0;u<9;u++)tab[law*5000+t][j][u]+=h[u];
                    }
                }
            }
        }
        for(auto& a:tab){
            for(auto& b:a)for(int x:b)output<<x<<" ";
            output<<"\n";
        }
        cout<<lang<<" "<<worstT<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
}
#endif
