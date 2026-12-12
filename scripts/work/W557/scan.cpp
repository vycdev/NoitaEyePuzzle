#include "hash.hpp"
ofstream hits(O+"hits.tsv");
int candidates=0;
bool verify(const V&z,int a,const V&y,int r,int mode,int k,int t,const unsigned char*c){
    candidates++;
    auto direct=encode(book[r],t?c:nullptr,mode);
    assert(z==direct);
    bool ok=firsts(z.data()+a,y.size())==firsts(y.data(),y.size());
    assert(ok==(conflict(direct.data()+a,y).second==255));
    if(ok)hits<<mode<<' '<<r<<' '<<a<<' '<<y.size()<<' '<<k<<' '<<t<<'\n';
    return ok;
}
void controls(){
    ifstream f(D+"plants");
    for(int k=0;k<48;k++){
        int m,r,a,n,j;f>>m>>r>>a>>n>>j;V y(n),e(n);
        for(int &x:y)f>>x;
        for(int &x:e)f>>x;
        assert(f);
        auto z=encode(book[r],nullptr,m);
        int checks=0;
        Index(z).roll(n,[&](int b,U h,int d){
            if(b!=a)return;
            checks++;
            assert(d==uniqueN(y)&&d<=83);
            for(auto &q:{y,e}){
                assert(q[0]!=head&&adjacent_find(q.begin(),q.end())==q.end());
                bool good=q==y;
                auto p=z.data()+a;
                assert((h==hashseq(q.data(),n))==good);
                assert((firsts(p,n)==firsts(q.data(),n))==good);
                assert(conflict(p,q).first==(good?n:j));
            }
        });
        assert(checks==1);
    }
}
int main(){
    load();for(int i=1;i<140;i++)power[i]=power[i-1]*B;
    controls();
    ifstream tc(D+"classes",ios::binary),ref(D+"tokens",ios::binary);
    vector<unsigned char> cs(nw);
    vector<unordered_map<U,V>> keys(9);
    for(int p=0;p<9;p++)for(int k=0;k<1000;k++){
        auto &q=wire[k][p];keys[p][hashseq(q.data(),q.size())].push_back(k);
        assert(uniqueN(q)==uniqueN(wire[0][p]));
    }
    int counts[2][1000][9]={},text[1000][9]={};
    ofstream stats(O+"scan.tsv"),out(O+"null.tsv");
    stats<<"mode panel placements glyphs min_types max_types same_types hits\n";
    out<<"case N1_class N1_blind T_class T_blind T_global_types T_same_types\n";
    for(int t=0;t<1000;t++){
        tc.read((char*)cs.data(),nw);assert(tc);
        int inventory=0,same=0;
        for(int m=0;m<(t?1:2);m++){
            int pos=0,used[128]={},lo[9],hi[9]={},eq[9]={},total[9]={},ng[9];
            fill_n(lo,9,999);
            for(int p=0;p<9;p++)ng[p]=uniqueN(wire[0][p]);
            for(int r=0;r<50;r++){
                auto &run=book[r];auto c=cs.data()+pos;
                auto z=encode(run,c,m);pos+=run.size();
                if(!t){
                    assert(z==encode(run,nullptr,m));
                    V v(z.size());for(int &x:v)x=ref.get();
                    assert(ref&&firsts(v.data(),v.size())==firsts(z.data(),z.size()));
                }
                for(int x:z)used[x]=1;
                Index ix(z);
                for(int p=0;p<9;p++){
                    auto &y=wire[0][p];int n=y.size();
                    U target=hashseq(y.data(),n);
                    ix.roll(n,[&](int a,U h,int d){
                        if(!t){
                            if(a%997==0)assert(h==hashseq(z.data()+a,n));
                            total[p]++;lo[p]=min(lo[p],d);hi[p]=max(hi[p],d);
                            eq[p]+=d==ng[p];
                            if(d<=83){
                                auto it=keys[p].find(h);
                                if(it!=keys[p].end())for(int k:it->second)
                                    counts[m][k][p]+=verify(z,a,wire[k][p],r,m,k,0,c);
                            }
                        }else{
                            same+=d==ng[p];
                            if(d<=83&&h==target)text[t][p]+=verify(z,a,y,r,m,0,t,c);
                        }
                    });
                }
            }
            assert(pos==nw);
            if(!m)inventory=accumulate(used,used+128,0);
            if(!t)for(int p=0;p<9;p++){
                stats<<m<<' '<<p<<' '<<total[p]<<' '<<ng[p]<<' '<<lo[p]<<' '<<hi[p]<<' '<<eq[p]<<' '<<counts[m][0][p]<<endl;
                if(!m)text[0][p]=counts[0][0][p],same+=eq[p];
            }
        }
        auto sum=[](int*v){return accumulate(v,v+9,0);};
        out<<t<<' '<<sum(counts[0][t])<<' '<<sum(counts[1][t])<<' '<<sum(text[t])<<' '<<sum(counts[1][0])<<' '<<inventory<<' '<<same<<'\n';
    }
    cout<<"48 plants + 48 corruptions passed, "<<candidates<<" candidates, "<<elapsed()<<" s\n";
}
