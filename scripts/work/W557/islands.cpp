#include "common.hpp"
struct Node{
    int child[136]={};
    int mask=0,count[9]={},first[9]={};
};
struct Record{
    int best=0,mult=0,r=-1,a=-1,b=-1;
};
struct Trie{
    vector<Node> nodes;
    bool backwards;
    int limit;
    Trie(const vector<V>&ys,bool rev,int length=0):nodes(1),backwards(rev),limit(length){
        for(int p=0;p<int(ys.size());p++){
            auto &q=ys[p];int n=q.size();
            for(int i=0;i<n;i++){
                int last[128]={},u=0;
                for(int l=1;i+l<=n&&(!limit||l<=limit);l++){
                    int x=q[rev?n-i-l:i+l-1];
                    int c=rev?(last[x]?last[x]:l):(last[x]?l-last[x]:0);
                    if(!rev||!last[x])last[x]=l;
                    if(!nodes[u].child[c]){
                        nodes[u].child[c]=nodes.size();
                        nodes.emplace_back();
                    }
                    u=nodes[u].child[c];
                    Node &v=nodes[u];v.mask|=1<<p;
                    int a=rev?n-i-l:i;
                    if(!v.count[p]||v.first[p]>a)v.first[p]=a;
                    v.count[p]++;
                }
            }
        }
    }
    bool search(const V&z,int r,Record*rec=nullptr)const{
        int n=z.size(),stamp[128]={},prev[128]={};
        for(int a=0;a+(limit?limit:1)<=n;a++){
            int u=0;
            for(int l=1;a+l<=n&&l<=135;l++){
                int x=z[backwards?n-a-l:a+l-1];
                bool fresh=stamp[x]!=a+1;
                int c=backwards?(fresh?l:prev[x]):(fresh?0:l-prev[x]);
                if(!backwards||fresh)prev[x]=l;
                stamp[x]=a+1;
                u=nodes[u].child[c];
                if(!u)break;
                if(l==limit)return true;
                if(!rec)continue;
                auto &v=nodes[u];
                for(int mask=v.mask;mask;mask&=mask-1){
                    int p=__builtin_ctz(mask);
                    auto &s=rec[p];
                    if(l>s.best)s={l,0,r,backwards?n-a-l:a,v.first[p]};
                    if(l==s.best)s.mult+=v.count[p];
                }
            }
        }
        return false;
    }
};
string signature(const int*x,int l,bool rev){
    string key;key.reserve(l);
    int seen[128]={},k=0;
    for(int i=0;i<l;i++){
        int c=x[rev?l-1-i:i];
        if(!seen[c])seen[c]=++k;
        key.push_back(seen[c]);
    }
    return key;
}
void tests(){
    ifstream f(D+"plants");
    for(int t=0;t<48;t++){
        int m,r,a,l,j;f>>m>>r>>a>>l>>j;
        V y(l),d(l),z=encode(book[r],nullptr,m);
        for(int &x:y)f>>x;
        for(int &x:d)f>>x;
        V u(z.begin()+a,z.begin()+a+l);
        for(bool rev:{false,true}){
            assert(Trie({y},rev,l).search(u,0));
            assert(!Trie({d},rev,l).search(u,0));
            assert(signature(u.data(),l,rev)==signature(y.data(),l,rev));
            assert(signature(u.data(),l,rev)!=signature(d.data(),l,rev));
        }
    }
}
int main(){
    load();tests();
    ofstream out(O+"islands.tsv");
    out<<"mode panel max_len multiplicity runo start payload_start\n";
    int L=0;
    for(int m=0;m<2;m++){
        Record values[2][9];
        for(int rev=0;rev<2;rev++){
            Trie trie(wire[0],rev);
            for(int r=0;r<50;r++)trie.search(encode(book[r],nullptr,m),r,values[rev]);
        }
        for(int p=0;p<9;p++){
            auto s=values[0][p];auto &q=wire[0][p];
            assert(s.best==values[1][p].best&&s.mult==values[1][p].mult);
            // Exhaustively enumerate exact ties with a separate canonical numbering.
            unordered_map<string,V> keys;
            for(int i=0;i+s.best<=int(q.size());i++)keys[signature(q.data()+i,s.best,false)].push_back(i);
            int total=0;
            for(int r=0;r<50;r++){
                auto z=encode(book[r],nullptr,m);
                for(int a=0;a+s.best<=int(z.size());a++){
                    auto it=keys.find(signature(z.data()+a,s.best,false));
                    if(it==keys.end())continue;
                    for(int i:it->second){
                        V y(q.begin()+i,q.begin()+i+s.best);
                        assert(conflict(z.data()+a,y).second==255);total++;
                    }
                }
            }
            assert(total==s.mult);
            L=max(L,s.best);
            out<<m<<' '<<p<<' '<<s.best<<' '<<s.mult<<' '<<s.r+1<<' '<<s.a<<' '<<s.b<<endl;
        }
    }
    cout<<"maximum "<<L<<" at "<<elapsed()<<endl;
    int n1[1000]={},t[1000]={};
    for(bool rev:{false,true}){
        unordered_map<string,int> keys;
        for(int m=0;m<2;m++)for(auto &run:book){
            auto z=encode(run,nullptr,m);
            for(int i=0;i+L<=int(z.size());i++)keys[signature(z.data()+i,L,rev)]|=1<<m;
        }
        for(int k=0;k<1000;k++){
            int ok=0;
            for(auto &q:wire[k])for(int j=0;j+L<=int(q.size());j++){
                auto it=keys.find(signature(q.data()+j,L,rev));
                if(it!=keys.end())ok|=it->second;
            }
            if(rev)assert(ok==n1[k]);else n1[k]=ok;
        }
        Trie trie(wire[0],rev,L);
        ifstream tc(D+"classes",ios::binary);
        vector<unsigned char> cs(nw);
        for(int k=0;k<1000;k++){
            tc.read((char*)cs.data(),nw);assert(tc);
            int pos=0,ok=n1[0]&2;
            for(auto &run:book){
                auto z=encode(run,cs.data()+pos);
                if(trie.search(z,0)){ok|=1;break;}
                pos+=run.size();
            }
            if(rev)assert(ok==t[k]);else t[k]=ok;
        }
        cout<<"direction "<<rev<<" "<<elapsed()<<endl;
    }
    assert(t[0]&&t[0]==n1[0]);
    ofstream nulls(O+"island_null.tsv");
    nulls<<"case N1_mask T_mask\n";
    for(int k=0;k<1000;k++)nulls<<k<<' '<<n1[k]<<' '<<t[k]<<'\n';
}
