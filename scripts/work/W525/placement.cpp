#define main original_graph_main
#include "graph.cpp"
#undef main
// Same ordinary subsequence, same special multisets. Uniform legal injection.
struct Segment {int j,l,h;Row ranks,ordinary;vector<int> idx;};
vector<Segment> split(const Packet& p,Key k){
    vector<Segment> all;
    for(int j=0;j<9;j++)for(auto [l,h]:runs[j]){
        Segment x={j,l,h,{},{},{}};
        for(int i=l;i<h;i++){
            int y=p[j][i];
            (k[y]?x.ranks:x.ordinary).push_back(y);
            x.idx.push_back(i);
        }
        if(!x.ranks.empty())all.push_back(x);
    }
    return all;
}
int worstT=0;
void place(Packet& p,vector<Segment>& segments){
    for(auto& x:segments){
        auto& row=p[x.j];
        for(int t=1;;t++){
            assert(t<=100000);worstT=max(worstT,t);
            fill(row.begin()+x.l,row.begin()+x.h,255);
            for(size_t i=0;i<x.ranks.size();i++){
                uint64_t n=x.idx.size()-i,cut=-n%n,y;
                do{y=rnd();}while(y<cut);
                swap(x.idx[i],x.idx[i+y%n]);
                row[x.idx[i]]=x.ranks[i];
            }
            int q=0;
            for(int j=x.l;j<x.h;j++)if(row[j]==255)row[j]=x.ordinary[q++];
            auto start=row.begin()+max(0,x.l-1),end=row.begin()+min(int(row.size()),x.h+1);
            if(adjacent_find(start,end)==end)break;
        }
    }
}
// Reverse counting, independent matrix pass with bitmask of panel presence.
F matrix(const Packet& p){
    int seen[83*83]={},cnt[83*83]={},back[83*83]={};
    int used[1027],m=0;
    for(int j=0;j<9;j++)for(auto [l,h]:runs[j]){
        auto& v=p[j];
        for(int i=h-1;i>l;i--){
            int z=v[i]*83+v[i-1];
            if(!cnt[z]++)used[m++]=z;
            seen[z]|=1<<j;
            if(i-2>=l&&v[i]==v[i-2])back[z]=1;
        }
    }
    F f={};
    for(int i=0;i<m;i++){
        int z=used[i];
        f[0]+=cnt[z]>1;f[1]+=cnt[z%83*83+z/83]>0;
        f[2]+=back[z];f[3]+=(seen[z]&(seen[z]-1))!=0;
    }
    f[1]/=2;
    return f;
}
#ifndef PLACEMENT_LIBRARY
int main(){
    auto start=chrono::steady_clock::now();
    ifstream mask(path+"mask.txt");
    ofstream output(path+"pool.txt"),zs(path+"mirrored.txt");
    array<string,9> bits;
    Packet p;
    for(int j=0;j<9;j++){int n;mask>>n>>bits[j];p[j].resize(n);}
    for(int mirrorIndex:{0,1}){
        for(int j=0;j<9;j++){
            if(mirrorIndex)reverse(bits[j].begin()+24,bits[j].end());
            runs[j].clear();ids[j].clear();
            for(int i=0;i<int(p[j].size());i++)if(bits[j][i]=='1'){
                if(bits[j][i-1]=='0')runs[j].push_back({i,i});
                runs[j].back().second++;
                ids[j].push_back(i);
            }
        }
        ifstream input(path+"primary.bin",ios::binary);
        for(int lang=0;lang<2;lang++){
            rnd.seed(525700+2*mirrorIndex+lang);
            vector<array<F,3>> pool(5000);
            for(int i=0;i<96;i++){
                Key k;input.read((char*)k.data(),83);
                for(int arm=0;arm<3;arm++){
                    for(auto& row:p)input.read((char*)row.data(),row.size());
                    assert(input);
                    if(mirrorIndex){
                        auto q=p;
                        for(int j=0;j<100;j++){
                            if(j)shuffleN(q);
                            auto f=counts(q);assert(matrix(q)==f);
                            for(int x:f)zs<<x<<" ";
                        }
                        zs<<"\n";
                    }
                    auto blocks=split(p,k);
                    auto v=p;
                    for(int j=0;j<5000;j++){
                        if(j)place(v,blocks);
                        if(j==1){
                            auto check=split(v,k);assert(check.size()==blocks.size());
                            for(size_t l=0;l<blocks.size();l++){
                                assert(check[l].ordinary==blocks[l].ordinary);
                                assert(is_permutation(check[l].ranks.begin(),check[l].ranks.end(),
                                    blocks[l].ranks.begin(),blocks[l].ranks.end()));
                            }
                        }
                        auto f=counts(v);assert(f==matrix(v));
                        for(int l=0;l<4;l++)pool[j][arm][l]+=f[l];
                    }
                }
            }
            for(auto& tri:pool){
                for(auto& a:tri)for(int x:a)output<<x<<" ";
                output<<"\n";
            }
            cout<<mirrorIndex<<" "<<lang<<" "<<worst<<" "<<worstT<<" "
                <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
        }
        assert(input.peek()==EOF);
    }
}
#endif
