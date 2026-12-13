#define W618_LIBRARY
#include "splitcheck.cpp"
using Set=unsigned;
struct Block{
    const Verse* line;
    int pos[48];int size;
    int score=0;
    Row repeated;
    bool support(Grid& g,Set* out,int h){
        int n=size;
        g.input=line->x.data();fill_n(g.letters,n,0u);
        bool any=false;
        for(int k=0;k<=n;k++){
            for(int i=0;i<k;i++)g.v[i]=i;
            for(int j=k;j<n;j++)g.c[j-k]=j;
            for(int d=0;d<4;d++){
                if(d&1)reverse(g.v,g.v+k);else reverse(g.c,g.c+n-k);
                memset(g.memo,-1,sizeof(g.memo[0])*(k+1));
                any|=g.visit(k,n-k);
            }
        }
        if(!any)return false;
        if(h>=0 && h<int(repeated.size())){
            int v=repeated[h];
            Set common=~0u,old=0;
            for(int i=0;i<n;i++)if(pos[i]==v){common&=g.letters[i];old=g.allow[i];}
            bool ok=false;
            for(;common;common&=common-1){
                for(int i=0;i<n;i++)if(pos[i]==v)g.allow[i]=common&-common;
                ok|=support(g,out,h+1);
            }
            for(int i=0;i<n;i++)if(pos[i]==v)g.allow[i]=old;
            return ok;
        }
        for(int i=0;i<n;i++)out[i]|=g.letters[i];
        return true;
    }
};
int verify(const Book& b,const Row& q,int s){
    Block blocks[12];int m=q.size(),num=0;
    Set domains[84];fill_n(domains,84,~0u);
    for(int id=b.ids[s+m-1];id>=b.ids[s];id--){
        const auto& line=b.lines[id];int offset=line.start-s;
        assert(num<12);Block& z=blocks[num++];z.line=&line;z.size=line.n;
        int labelCount[84]={},letterCount[32]={};
        Set allowed[48]={};
        for(int h:line.x)allowed[++letterCount[__builtin_ctz(h)]]|=h;
        for(int j=0;j<line.n;j++){
            int t=j+offset;
            int h=t<0||t>=m?83:q[t];z.pos[j]=h;
            if(h==83)continue;
            int c=++labelCount[h];
            domains[h]&=allowed[c];
            if(!domains[h])return 0;
            if(c==2)z.repeated.push_back(h);
            if(c>=2)z.score++;
        }
    }
    int order[12];for(int i=0;i<num;i++)order[i]=i;
    stable_sort(order,order+num,[&](int i,int j){return blocks[i].score>blocks[j].score;});
    for(int stage=1;stage<=2;stage++){
        bool changed;
        do{
            changed=false;
            for(int i=0;i<num;i++){
                Block& block=blocks[order[i]];Grid g;Set out[48]={};
                for(int j=0;j<block.size;j++)g.allow[j]=domains[block.pos[j]];
                if(!block.support(g,out,stage==1?-1:0))return stage;
                for(int j=0;j<block.size;j++){
                    int v=block.pos[j];if(v==83)continue;
                    Set old=domains[v];domains[v]&=out[j];
                    if(!domains[v])return stage;
                    changed|=domains[v]!=old;
                }
            }
        }while(changed);
    }
    return 3;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vowel=readrow();vector<Row> qs;
    for(int p=0;p<9;p++)qs.push_back(readrow());
    int cases;cin>>cases;
    while(cases--){readrow();readrow();int s;cin>>s;}
    for(int r=0;r<100;r++){
        Book b;int count;cin>>count;Row plant;
        while(count--){
            Row x=readrow();b.add(x);
            Row a,c;for(int j=0;j<int(x.size());j++)((j+count)%4?a:c).push_back(x[j]);
            reverse(c.begin(),c.end());
            plant.insert(plant.end(),c.begin(),c.end());plant.insert(plant.end(),a.begin(),a.end());
        }
        plant.resize(135);assert(verify(b,plant,0)==3);
        auto& q=qs[4];int bins[4]={};Row residual;
        for(int s=0;s+int(q.size())<=int(b.ids.size());s++){
            int k=verify(b,q,s);bins[k]++;
            if(k>=2)residual.push_back(2*s+(k==3));
        }
        cout<<r;for(int z:bins)cout<<" "<<z;
        for(int z:residual)cout<<" "<<z;cout<<"\n";cout.flush();
    }
    assert(cin);
}
