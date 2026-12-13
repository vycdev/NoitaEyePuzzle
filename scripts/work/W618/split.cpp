#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <array>
#include <numeric>
using namespace std;
using Row=vector<int>;
using Bits=uint64_t;
using Set=uint32_t;
Row vowel;
Row readrow(){
    int n;cin>>n;Row x(n);for(int& v:x)cin>>v;return x;
}
struct Line{
    Row x;int n,nv=0;Set inventory=0;
    Line(Row y):x(y),n(x.size()){
        assert(n<63);
        for(int v:x){nv+=vowel[v];inventory|=1u<<v;}
    }
    bool support(const Set* d,Set* out,const Bits* cuts=nullptr) const{
        fill_n(out,n,0u);
        bool any=false;
        Bits choices=cuts?(cuts[0]|cuts[1]|cuts[2]|cuts[3]):((1ull<<nv)|(1ull<<(n-nv)));
        for(;choices;choices&=choices-1){
            int k=__builtin_ctzll(choices);
            // Input t chooses output on rail 1 at i or on rail 2 at t-i.
            // Second mask uses bit n-1-(t-i) to align with bit i.
            Bits a[2][32]={},b[2][32]={},wa[2]={},wb[2]={};
            for(int j=0;j<n;j++){
                for(int r=0;r<2;r++){
                    int bit=j<k?(r?k-1-j:j):(r?j:n-1-j+k);
                    Bits z=1ull<<bit;
                    if(d[j]==~0u)(j<k?wa[r]:wb[r])|=z;
                    else for(Set v=d[j];v;v&=v-1)
                        (j<k?a[r]:b[r])[__builtin_ctz(v)]|=z;
                }
            }
            for(int u=0;u<2;u++)for(int w=0;w<2;w++){
                if(cuts && !(cuts[u+2*w]>>k&1))continue;
                Bits f[64];f[0]=1;
                int t=0;
                while(t<n && f[t]){
                    Bits first=a[u][x[t]]|wa[u],second=(b[w][x[t]]|wb[w])>>(n-1-t);
                    f[t+1]=((f[t]&first)<<1)|(f[t]&second);
                    t++;
                }
                if(t<n || !f[n])continue;
                any=true;
                Bits g=1ull<<k;
                assert(f[n]==g);
                for(t=n-1;t>=0;t--){
                    Bits p=(g>>1)&f[t]&(a[u][x[t]]|wa[u]);
                    Bits q=g&f[t]&((b[w][x[t]]|wb[w])>>(n-1-t));
                    g=p|q;
                    for(p&=~wa[u];p;p&=p-1){
                        int i=__builtin_ctzll(p);out[u?k-1-i:i]|=1u<<x[t];
                    }
                    q=(q<<(n-1-t))&~wb[w];
                    for(;q;q&=q-1){
                        int i=__builtin_ctzll(q);out[w?i:n-1-i+k]|=1u<<x[t];
                    }
                }
                assert(g==1);
            }
        }
        return any;
    }
};
struct Book{
    vector<Line> lines;
    Row ids,cols;
    void add(Row x){
        for(int j=0;j<int(x.size());++j){ids.push_back(lines.size());cols.push_back(j);}
        lines.emplace_back(x);
    }
};
struct Query{
    int m;
    Row x;
    int freq[83]={};
    Query(Row q):m(q.size()),x(q){for(int v:x)freq[v]++;}
};
int test(const Book& b,const Query& q,int s){
    int base=b.ids[s],n=b.ids[s+q.m-1]-base+1;
    Set domain[83];fill_n(domain,83,~0u);
    for(int t=0;t<q.m;t++){
        int v=q.x[t];
        if(q.freq[v]>1 && !(domain[v]&=b.lines[b.ids[s+t]].inventory))return 0;
    }
    int pass=0;bool changed;
    do{
        pass++;changed=false;
        int off=-b.cols[s];
        for(int i=0;i<n;++i){
            auto& line=b.lines[base+i];Set d[64],out[64];
            for(int t=0;t<line.n;t++){
                int j=t+off;
                d[t]=(j<0||j>=q.m)?~0u:domain[q.x[j]];
            }
            if(!line.support(d,out))return pass;
            for(int t=0;t<line.n;t++)if(d[t]!=~0u){
                auto& z=domain[q.x[t+off]];
                Set a=z&out[t];
                if(!a)return pass;
                if(z!=a){z=a;changed=true;}
            }
            off+=line.n;
        }
    }while(changed);
    return -1;
}
void tiny(){
    int v=find(vowel.begin(),vowel.end(),1)-vowel.begin(),c=find(vowel.begin(),vowel.end(),0)-vowel.begin();
    int u=find(vowel.begin()+v+1,vowel.end(),1)-vowel.begin(),e=find(vowel.begin()+c+1,vowel.end(),0)-vowel.begin();
    Row x={v,c,u,e,e};Line line(x);
    Set options[]={1u<<v,1u<<u,1u<<c,1u<<e,line.inventory};
    for(int z=0;z<3125;z++){
        Set d[5],out[5],want[5]={};
        int h=z;for(int i=0;i<5;i++){d[i]=options[h%5];h/=5;}
        for(int mask=0;mask<32;mask++)if(__builtin_popcount(mask)==2){
            for(int a=0;a<8;a++){
                Row rails[2];
                for(int j=0;j<5;j++)rails[mask>>j&1].push_back(x[j]);
                if(a&1)reverse(rails[0].begin(),rails[0].end());
                if(a&2)reverse(rails[1].begin(),rails[1].end());
                if(a&4)swap(rails[0],rails[1]);
                Row y=rails[0];y.insert(y.end(),rails[1].begin(),rails[1].end());
                bool ok=true;
                for(int t=0;t<5;t++)ok&=bool(d[t]&(1u<<y[t]));
                if(ok)for(int t=0;t<5;t++)want[t]|=1u<<y[t];
            }
        }
        assert(line.support(d,out)==bool(want[0]));
        assert(equal(want,want+5,out));
    }
}
#ifndef W618_LIBRARY
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();tiny();vector<Query> qs;
    for(int p=0;p<9;p++)qs.emplace_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    for(int r=0;r<100;r++){
        Book b;int count;cin>>count;b.lines.reserve(count);Row plant;
        while(count--){
            Row x=readrow();b.add(x);
            Row rails[2];
            for(int i=0;i<int(x.size());i++)rails[vowel[x[(i+3)%x.size()]]].push_back(x[i]);
            for(int j=0;j<2;j++)if(count>>j&1)reverse(rails[j].begin(),rails[j].end());
            if(count&4)swap(rails[0],rails[1]);
            for(auto& z:rails)plant.insert(plant.end(),z.begin(),z.end());
        }
        int start=r%3==0?0:r%3==1?int(plant.size())/2:int(plant.size())-135;
        Query pos(Row(plant.begin()+start,plant.begin()+start+135));
        assert(test(b,pos,start)==-1);
        for(int p=0;p<9;p++){
            auto& q=qs[p];int counts[4]={},first=-1,deep=0;
            for(int s=0;s+q.m<=int(b.ids.size());s++){
                int k=test(b,q,s);
                counts[k<0?3:min(2,k)]++;
                if(k<0 && first<0)first=s;
                deep=max(deep,k);
            }
            cout<<r/50<<" "<<r%50+1<<" "<<p;
            for(int k:counts)cout<<" "<<k;
            cout<<" "<<first<<" "<<deep<<"\n";
        }
        cout.flush();
    }
    assert(cin);
}
#endif
