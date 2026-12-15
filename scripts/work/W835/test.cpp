#include "core.hpp"

// Tiny oracle loops over full named tables BEFORE conditioning on outputs.
// Uses literal intervals copied into and out of a separate list.
int direct(const Model &m,int r0,int r1,int mask,int word){
    auto d=m.deck;
    int out=0;
    I state=m.seed;
    for(int t=0;t<3;++t){
        int l=(word>>t)&1;
        int r=l?r1:r0;
        out=m.n*out+d[r];
        swap(d[0],d[r]);
        int lo=(mask>>l&1)?r:1;
        int hi=(mask>>l&1)?m.n-1:r;
        vector<int> part(d.begin()+lo,d.begin()+hi+1);
        for(int i=part.size()-1;i>=1-m.extra;--i){
            state=16807*state%2147483647;
            int k=(2*i*state+2147483647)/(2*2147483647LL);
            swap(part[i],part[k]);
        }
        copy(part.begin(),part.end(),d.begin()+lo);
    }
    return out;
}
void tiny(){
    Text book;
    vector<int> offsets;
    for(int w=0;w<9;++w) {
        offsets.push_back(book.size());
        for(int t=0;t<3;++t) book.push_back((w>>t)&1);
    }
    Library lib(book,offsets,3);
    I cases=0,matched=0,pairs=0,tables=0,dead=0,bit=0;
    Times seconds;
    for(int n:{3,4}) {
        int count=n*n*n;
        Deck d;
        iota(d.begin(),d.end(),0);
        do for(int extra:{0,1}){
            Model m{d,n,extra,S};
            vector<PairSet> oracle(count*count);
            for(int r=1;r<n;++r)for(int s=1;s<n;++s)if(r!=s)
                for(int mask=0;mask<4;++mask){
                    ++tables;
                    vector<int> outputs;
                    for(int i=0;i<9;++i)outputs.push_back(direct(m,r,s,mask,i));
                    for(int i=0;i<9;++i)for(int j=0;j<9;++j)
                        oracle[outputs[i]*count+outputs[j]].emplace(3*i,3*j);
                }
            auto states=jump_table(S,n,3);
            vector<Text> seq;
            for(int i=0;i<count;++i) seq.push_back({U(i/n/n),U(i/n%n),U(i%n)});
            for(int i=0;i<count;++i)for(int j=0;j<count;++j) {
                Budget a,b;
                auto z=test(lib,m,{seq[i],seq[j]},3,3,a,b,states,seconds);
                assert(z.pairs==oracle[i*count+j]);
                ++cases;
                matched+=!z.pairs.empty();
                pairs+=z.pairs.size();
                dead+=z.joins[1]; bit+=z.joins[2];
            }
        }while(next_permutation(d.begin(),d.begin()+n));
    }
    cout<<cases<<" "<<tables<<" "<<matched<<" "<<pairs<<" "<<dead<<" "<<bit<<endl;
}

template<class T> void dump(const T &v,int n=-1) {
    for(int i=0;i<(n<0?int(v.size()):n);++i)cout<<" "<<v[i];
}
void report(const Level &z){
    for(int k:{0,1}){
        auto &log=z.log[k];
        int n=log.tally.last+1;
        set<int> starts;
        for(auto &x:z.hits[k])starts.insert(x.off);
        cout<<"L "<<n-1<<" "<<z.hits[k].size()<<" "<<starts.size()<<" "<<log.digest;
        dump(log.fails); dump(log.earliest); dump(log.tally.paths,n); dump(log.tally.mass,n);
        cout<<"\n";
    }
    cout<<"J "<<z.pairs.size()<<" "<<z.joins[0]<<" "<<z.joins[1]<<" "<<z.joins[2]<<"\n";
}
void solve(){
    string file,tag;
    int count;
    while(cin>>file>>count){
        auto book=readtext(file);
        vector<int> starts(count);
        for(auto &i:starts)cin>>i;
        Library lib(book,starts,64);
        int tasks;
        cin>>tasks;
        while(tasks--){
            Model m{};
            m.n=83;
            cin>>tag>>m.seed>>m.extra;
            for(U &x:m.deck){int i;cin>>i;x=i;}
            array<Text,2> wire{Text(64),Text(64)};
            for(auto &seq:wire)for(U &x:seq){int i;cin>>i;x=i;}
            assert(cin);
            Key keys[2]{};
            bool check=tag[0]=='p';
            if(check)for(auto &key:keys)for(U &x:key){int i;cin>>i;x=i;}
            auto states=jump_table(m.seed,83,64);
            Budget a,b;
            Times seconds;
            cout<<"T "<<tag<<"\n";
            int cap=0;
            try{
                for(int u:{24,40,64}){
                    int v=u==24?20:u;
                    auto z=test(lib,m,wire,u,v,a,b,states,seconds);
                    if(check){
                        for(int k:{0,1}) {
                            Hit h{};h.off=starts[k];
                            for(int t=0;t<(k?v:u);++t) {
                                int c=book[h.off+t];
                                h.key[c]=keys[k][c];
                            }
                            assert(any_of(z.hits[k].begin(),z.hits[k].end(),[&](const Hit &x){return same_hit(h,x);}));
                        }
                        if(tag[1]=='+') {
                            for(int i:{0,2})for(int j:{1,3})
                                assert(z.pairs.count({starts[i],starts[j]}));
                        }else assert(z.pairs.empty() && z.joins[2]>0);
                    }
                    report(z);
                    if(z.pairs.empty())break;
                }
            }catch(int what){cap=what;}
            cout<<"R "<<a.visits<<" "<<a.joins<<" "<<cap<<" "<<seconds.a<<" "<<seconds.b<<endl;
        }
    }
}
int main(int argc,char **){
    ios::sync_with_stdio(false);
    if(argc>1)tiny();
    else solve();
}
