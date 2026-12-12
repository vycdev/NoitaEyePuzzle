// Anonymous necessary-condition census. No listing or ranking of candidate keys.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstring>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

using Deck=array<unsigned char,83>;
using Counts=array<int,83>;
using Scores=array<int,6>;
using Word=array<int,27>;
using Panel=vector<int>;
using Packet=vector<Panel>;

Deck identity(){
    Deck d{};
    iota(d.begin(),d.end(),0);
    return d;
}

Counts direct(const Packet& packet,const Word& steps,int period){
    Counts hist{};
    for(const auto& row:packet){
        Deck d=identity();
        int t=0;
        for(int j:row){
            int q=j+steps[t];
            if(q>=83) q-=83;
            if(++t==period) t=0;
            auto c=d[j];
            ++hist[c];
            if(q>j) memmove(&d[j],&d[j+1],q-j);
            else memmove(&d[q+1],&d[q],j-q);
            d[q]=c;
        }
    }
    return hist;
}

// Compile the common prefix as a permutation and its list of accessed slots.
// Variable suffix steps operate by ordinary interval rotation.
struct Block{
    Deck perm;
    Panel hits,suffix;
};
using Program=vector<vector<Block>>;

Program compile_blocks(const Packet& packet,int period){
    const int prefix[]={5,9,22,28,12,20,20,28,13,28,20,20,28,20,9,5,4,28,13,9,20,28};
    Program prog;
    for(const auto& row:packet){
        vector<Block> blocks;
        for(int start=0; start<(int)row.size(); start+=period){
            Block b{identity(),{},{}};
            for(int t=0;t<period && start+t<(int)row.size();++t){
                int j=row[start+t];
                if(t>=22) b.suffix.push_back(j);
                else{
                    b.hits.push_back(b.perm[j]);
                    int q=(j+prefix[t])%83;
                    while(j!=q){
                        int next=j+(q>j?1:-1);
                        swap(b.perm[j],b.perm[next]);
                        j=next;
                    }
                }
            }
            blocks.push_back(b);
        }
        prog.push_back(blocks);
    }
    return prog;
}

Counts composed(const Program& prog,const Word& steps){
    Counts hist{};
    for(const auto& blocks:prog){
        Deck d=identity();
        for(const auto& b:blocks){
            for(int p:b.hits) ++hist[d[p]];
            Deck tmp;
            for(int k=0;k<83;++k) tmp[k]=d[b.perm[k]];
            d=tmp;
            int k=22;
            for(int p:b.suffix){
                ++hist[d[p]];
                int q=(p+steps[k++])%83;
                if(q>p) rotate(d.begin()+p,d.begin()+p+1,d.begin()+q+1);
                else rotate(d.begin()+q,d.begin()+p,d.begin()+p+1);
            }
        }
    }
    return hist;
}

Scores score(const Counts& h){
    int freq[1019]={},punct[1019]={};
    int hi=0;
    Scores s{};
    for(int i=0;i<83;++i){
        ++freq[h[i]];
        hi=max(hi,h[i]);
        if(i>=30){
            s[3]+=h[i];
            if(i<68){
                s[4]+=h[i];
                ++punct[h[i]];
            }
        }
    }
    int seen=0,other=0;
    for(int i=0;i<=hi;++i){
        s[0]+=i*min(freq[i],max(0,53-seen));
        s[1]+=i*min(freq[i],max(0,38-seen));
        s[2]+=i*min(freq[i],max(0,27-seen));
        s[5]+=i*min(punct[i],max(0,27-other));
        seen+=freq[i]; other+=punct[i];
    }
    return s;
}

int main(){
    Word steps{};
    for(int i=0;i<22;i++) cin>>steps[i];
    int tests;
    cin>>tests;
    Packet packet;
    for(int n=0;n<tests;n++){
        packet.clear();
        int count,period;
        cin>>count>>period;
        for(int i=22;i<period;i++) cin>>steps[i];
        for(int j=0;j<count;j++){
            int length;
            cin>>length;
            Panel x(length);
            for(auto& c:x) cin>>c;
            packet.push_back(x);
        }
        Counts expected{};
        Scores values{};
        for(int& v:expected) cin>>v;
        for(int& v:values) cin>>v;
        assert(cin && direct(packet,steps,period)==expected);
        assert(composed(compile_blocks(packet,period),steps)==expected);
        assert(score(expected)==values);
    }
    cout<<"controls "<<tests<<endl;
    int total=1;
    for(int len=0;len<=5;len++,total*=29){
        auto prog=compile_blocks(packet,22+len);
        array<array<int,1019>,6> buckets{};
        for(int z=0;z<total;++z){
            int u=z;
            for(int i=0;i<len;i++){
                steps[22+i]=1+u%29;
                u/=29;
            }
            auto h=direct(packet,steps,22+len);
            assert(h==composed(prog,steps));
            auto s=score(h);
            for(int i=0;i<6;i++) buckets[i][s[i]]++;
        }
        for(int i=0;i<6;++i){
            cout<<len<<" "<<i;
            for(int j=0;j<=1018;j++)
                if(buckets[i][j]) cout<<" "<<j<<"="<<buckets[i][j];
            cout<<endl;
        }
    }
}
