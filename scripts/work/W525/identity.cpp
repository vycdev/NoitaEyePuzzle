#define BLOCK_LIBRARY
#include "blocks.cpp"
struct Group{
    vector<pair<int,int>> fixedSites;
    Row labels;
};
int tries=0;
void assign(Packet& p,Group& g){
    for(int t=1;;t++){
        tries=max(tries,t);assert(t<=100000);
        shuffle(g.labels.begin(),g.labels.end(),rnd);
        int a=0;
        for(auto [j,i]:g.fixedSites)p[j][i]=g.labels[a++];
        bool ok=true;
        for(auto [j,i]:g.fixedSites){
            auto& v=p[j];
            if((i&&v[i]==v[i-1])||(i+1<int(v.size())&&v[i]==v[i+1])){ok=false;break;}
        }
        if(ok)break;
    }
}
// Compare a sparse set of incident edges to a full reverse scan.
int feature(const Packet& p,const Key& special){
    uint8_t cnt[83*83]={};int total=0;
    for(int j=0;j<9;j++)for(auto [l,h]:runs[j]){
        auto& row=p[j];
        for(int i=h-1;i>l;i--){
            int x=row[i],y=row[i-1];
            if(special[x]!=special[y])total+=++cnt[x*83+y]==2;
        }
    }
    return total;
}
int bySites(const Packet& p,const Key& special,const vector<pair<int,int>>& centers){
    uint8_t hit[83*83]={};int out=0;
    for(auto [j,i]:centers){
        auto& v=p[j];
        int x=v[i];
        if(i>0 && !special[v[i-1]] && binary_search(ids[j].begin(),ids[j].end(),i-1))
            out+=hit[83*v[i-1]+x]++==1;
        if(i+1<int(v.size()) && !special[v[i+1]] && binary_search(ids[j].begin(),ids[j].end(),i+1))
            out+=hit[83*x+v[i+1]]++==1;
    }
    return out;
}
int main(){
    auto start=chrono::steady_clock::now();
    ifstream input(path+"identity.bin",ios::binary),mask(path+"mask.txt");
    ofstream output(path+"identity.txt");
    Packet p;
    for(int j=0;j<9;j++){
        int n;string bits;mask>>n>>bits;
        p[j].resize(n);
        for(int i=0;i<n;i++)if(bits[i]=='1'){
            if(bits[i-1]=='0')runs[j].push_back({i,i});
            runs[j].back().second++;
            ids[j].push_back(i);
        }
    }
    for(int c=0;c<4;c++){
        rnd.seed(5251100+c);
        vector<array<int,3>> tab(6000);
        for(int i=0;i<256;i++){
            Key k;input.read((char*)k.data(),83);
            for(int arm=0;arm<3;arm++){
                for(auto& row:p)input.read((char*)row.data(),row.size());
                assert(input);
                auto parts=prepare(p,k);
                Group all;
                array<Group,9> per;
                for(int j=0;j<9;j++)for(int x:ids[j])if(k[p[j][x]]){
                    for(auto g:{&all,&per[j]}){
                        g->labels.push_back(p[j][x]);
                        g->fixedSites.push_back({j,x});
                    }
                }
                for(int mode=0;mode<3;mode++){
                    auto q=p;
                    for(int t=0;t<2000;t++){
                        if(t){
                            if(mode==0)inject(q,parts);
                            else if(mode==1)assign(q,all);
                            else for(auto& g:per)assign(q,g);
                        }
                        int z=feature(q,k);
                        if(mode)assert(z==bySites(q,k,all.fixedSites));
                        else assert(z==measure(q,k)[3]);
                        tab[2000*mode+t][arm]+=z;
                    }
                }
            }
        }
        for(auto& row:tab)output<<row[0]<<" "<<row[1]<<" "<<row[2]<<"\n";
        cout<<c<<" "<<tries<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
    assert(input.peek()==EOF);
}
