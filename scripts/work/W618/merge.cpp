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
struct Rail{
    Bits pos[32]={},all=0;
    Set letter[64]={};
    void put(int j,int v){
        assert(j>=0 && j<64 && v>=0 && v<32);
        pos[v]|=1ull<<j;all|=1ull<<j;letter[j]=1u<<v;
    }
    Bits allowed(Set a) const{
        Bits z=0;
        for(;a;a&=a-1)z|=pos[__builtin_ctz(a)];
        return z;
    }
    Set collect(Bits a) const{
        Set z=0;
        for(;a;a&=a-1)z|=letter[__builtin_ctzll(a)];
        return z;
    }
};
struct Line{
    int n,nv=0;Set inventory=0;
    Rail V[2],C[2];
    Line(Row x):n(x.size()){
        assert(n<63);
        for(int v:x){nv+=vowel[v];inventory|=1u<<v;}
        int i=0,j=0;
        for(int v:x){
            if(vowel[v]){V[0].put(i,v);V[1].put(nv-1-i,v);i++;}
            else{C[0].put(n-1-j,v);C[1].put(nv+j,v);j++;}
        }
    }
    // A bit i before output t means i vowels and t-i others have been consumed.
    // C indices run backwards from n-1, so a right shift aligns C with i.
    bool support(const Set* d,Set* out) const{
        fill_n(out,n,0u);
        Bits A[2][64],B[2][64];
        for(int t=0;t<n;t++)for(int k=0;k<2;k++){
            A[k][t]=d[t]==~0u?V[k].all:V[k].allowed(d[t]);
            B[k][t]=(d[t]==~0u?C[k].all:C[k].allowed(d[t]))>>(n-1-t);
        }
        bool found=false;
        for(int a=0;a<2;a++)for(int b=0;b<2;b++){
            Bits f[64];f[0]=1;
            int t=0;
            while(t<n && f[t]){
                f[t+1]=((f[t]&A[a][t])<<1)|(f[t]&B[b][t]);t++;
            }
            if(t<n || !f[n])continue;
            Bits g=1ull<<nv;
            assert(f[n]==g);found=true;
            for(t=n-1;t>=0;t--){
                Bits u=(g>>1)&A[a][t]&f[t],w=g&B[b][t]&f[t];
                if(d[t]!=~0u)out[t]|=V[a].collect(u)|C[b].collect(w<<(n-1-t));
                g=u|w;
            }
            assert(g==1);
        }
        return found;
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
    Row x={v,c,u,e,u,e};Line line(x);
    Set options[]={1u<<v,1u<<u,1u<<c,1u<<e,line.inventory};
    for(int z=0;z<15625;z++){
        Set d[6],out[6],want[6]={};
        int h=z;for(int i=0;i<6;i++){d[i]=options[h%5];h/=5;}
        for(int mask=0;mask<64;mask++)if(__builtin_popcount(mask)==3){
            for(int a=0;a<4;a++){
                Row p={v,u,u},q={c,e,e};
                if(a&1)reverse(p.begin(),p.end());
                if(a&2)reverse(q.begin(),q.end());
                Set candidate[6];bool ok=true;
                for(int t=0;t<6;t++){
                    Row& y=(mask>>t&1)?p:q;
                    candidate[t]=1u<<y.back();y.pop_back();
                    ok&=bool(d[t]&candidate[t]);
                }
                if(ok)for(int t=0;t<6;t++)want[t]|=candidate[t];
            }
        }
        assert(line.support(d,out)==bool(want[0]));
        assert(equal(want,want+6,out));
    }
}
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
            Row rails[2];for(int v:x)rails[vowel[v]].push_back(v);
            for(int j=0;j<2;j++)if(count>>j&1)reverse(rails[j].begin(),rails[j].end());
            for(int i=0;i<int(x.size());i++){
                int k=(i%3==0);
                if(rails[k].empty())k^=1;
                plant.push_back(rails[k].back());rails[k].pop_back();
            }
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
