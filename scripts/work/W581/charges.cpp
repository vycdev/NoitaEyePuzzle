#define JOINT_LIB
#include "joint.cpp"
#include <map>
using T=array<B,20>;
const int unit=60;
struct Block {
    int p,e;
    vector<V> words;
    Block(int start,const vector<int> &w,const V &v){
        p=e=start;
        vector<V> a;
        for(int k:w){
            a.emplace_back(v.begin()+e,v.begin()+e+k);
            for(auto &c:a.back())c%=32;
            e+=k;
        }
        sort(a.begin(),a.end());
        do{
            V &z=words.emplace_back();
            for(auto &u:a)z.insert(z.end(),u.begin(),u.end());
        }while(next_permutation(a.begin(),a.end()));
    }
};
struct Dataset {
    vector<vector<Block>> blocks;
    vector<Masks> masks;
    vector<vector<int>> idx;
    Dataset(Book &b){
        for(int i=0;i<50;i++){
            auto &bl=blocks.emplace_back();
            auto &loc=idx.emplace_back();
            masks.push_back(possible(b.runs[i][0],b.lengths[i]));
            for(auto &w:b.lengths[i]){
                auto &z=bl.emplace_back(loc.size(),w,b.runs[i][0]);
                loc.resize(z.e,bl.size()-1);
            }
        }
    }
};
struct Part{
    const Block* block;
    int offset;
    vector<int> slots;
};
long long nodes,baseCuts,chargeCuts,attempts;
struct Solver{
    const Groups g;
    int k,ub,rank[160],n;
    Mask a[160];
    vector<Part> parts;
    Solver(const V &x):g(group(x)),k(x.size()),ub(k){
        fill_n(rank,k,-1);n=0;
        for(int i=0;i<int(g.size());i++){
            assert(g[i].size()<=6);
            for(int j:g[i]){rank[j]=i;n++;}
        }
        parts.resize(k);
    }
    void go(int depth){
        nodes++;
        if(nodes%16384==0&&elapsed()>600){cout<<"UNKNOWN "<<k<<" "<<ub<<" "<<nodes<<" "<<elapsed()<<endl;exit(0);}
        T price[50];
        int loss=0;
        for(int r=0;r<int(g.size());r++){
            int top=1;
            auto &s=g[r];auto &f=price[r];f.fill(0);
            Mask seen=0;
            for(int j:s){
                seen|=a[j];
                for(Mask z=a[j];z;z&=z-1)++f[__builtin_ctz(z)];
            }
            for(Mask z=seen;z;z&=z-1){
                B &c=f[__builtin_ctz(z)];top=max(top,int(c));c=unit/c;
            }
            loss+=s.size()-top;
        }
        if(loss>=ub){baseCuts++;return;}
        if(!depth){
            assert(loss==viaSubsets(g,a));ub=loss;return;
        }
        int load=-int(g.size())*unit;
        for(auto &s:g)for(int j:s)if(!(a[j]&(a[j]-1)))load+=price[rank[j]][__builtin_ctz(a[j])];
        double best=-1;
        int which=-1;
        int mins[160];
        for(int i=0;i<depth;i++){
            auto &l=parts[i];
            int lo=100000,sum=0;
            for(auto &w:l.block->words){
                int z=0;
                for(int j:l.slots)z+=price[rank[j]][w[j+l.offset]];
                lo=min(lo,z);sum+=z;
            }
            load+=lo;mins[i]=lo;
            if(load>(ub-1)*unit){chargeCuts++;return;}
            int d=l.block->words.size();
            double merit=(double(sum)/d-lo+l.slots.size()*4)/d;
            if(merit>best){best=merit;which=i;}
        }
        assert(which>=0);
        swap(parts[which],parts[depth-1]);
        auto &l=parts[depth-1];
        Mask copy[160];
        for(int j:l.slots)copy[j]=a[j];
        // Nonminimal word orders also have to fit the available charge.
        vector<pair<int,int>> branches;
        for(int i=0;i<int(l.block->words.size());i++){
            auto &w=l.block->words[i];int z=load-mins[which];
            for(int j:l.slots)z+=price[rank[j]][w[j+l.offset]];
            if(z<=(ub-1)*unit)branches.emplace_back(z,i);
        }
        sort(branches.begin(),branches.end());
        for(auto [z,i]:branches){
            if(z>(ub-1)*unit || loss>=ub)break;
            auto &w=l.block->words[i];
            for(int j:l.slots)a[j]=1u<<w[j+l.offset];
            go(depth-1);
        }
        for(int j:l.slots)a[j]=copy[j];
        swap(parts[which],parts[depth-1]);
    }
    void window(Dataset &data,int r,int p){
        auto &m=data.masks[r];
        copy_n(m.data()+p,k,a);
        int d=0;
        for(int i=data.idx[r][p];i<=data.idx[r][p+k-1];i++){
            auto &l=data.blocks[r][i];
            auto &b=parts[d];b.block=&l;b.offset=p-l.p;b.slots.clear();
            for(int j=max(0,l.p-p);j<min(k,l.e-p);j++)
                if(rank[j]>=0 && (a[j]&(a[j]-1)))b.slots.push_back(j);
            d+=!b.slots.empty();
        }
        go(d);
    }
};
#ifndef CHARGE_LIB
int main(){
    Book b(0);Dataset data(b);auto panels=eyes();
    for(int i=0;i<360;i++){
        V x(panels[i%9].begin(),panels[i%9].begin()+30);
        int r=i%50,p=i*7%1000;
        for(int j=0;j<30;j++)x[j]%=11;
        auto g=group(x);
        bool ok=true;for(auto &s:g)if(s.size()>6)ok=false;
        if(!ok)continue;
        Solver check(x);
        auto l=build(b,r,p,x.size(),check.g);
        Mask z[160];int n=1;
        for(auto &a:l)if(n<50000)n*=a.choices.size();
        if(n>50000)continue;
        check.window(data,r,p);
        assert(check.ub==brute(check.g,l,0,z));attempts++;
    }
    cout<<"tiny "<<attempts<<endl;
    for(int i:{2,3,7,8,6,5,4,0,1}){
        Solver s(panels[i]);int k=s.k;
        nodes=baseCuts=chargeCuts=0;
        vector<vector<pair<int,int>>> list(k+1);
        for(int r=0;r<50;r++)for(int p=0;p+k<=int(data.masks[r].size());p++){
            auto m=data.masks[r].data()+p;
            int lb=viaSubsets(s.g,m);
            list[lb].emplace_back(r,p);
        }
        for(int lb=0;lb<s.ub;lb++){
            for(auto [r,p]:list[lb])s.window(data,r,p);
            cout<<k<<" "<<lb<<" "<<s.ub<<" "<<list[lb].size()<<" "<<nodes<<" "<<baseCuts<<" "<<chargeCuts<<" "<<elapsed()<<endl;
        }
        cout<<"minimum "<<k<<" "<<s.ub<<" "<<elapsed()<<endl;
    }
}
#endif
