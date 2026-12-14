#define W731_FORK
#include "affine.cpp"

// Primary: ordinary domain images from t=1, with three singleton sets from
// the common entering rank. Split once per (rank,choice), before merging.
Test first(Automaton &f,const Rule &c) {
    f.assign(c,0,false);
    Test r;
    for(int k=0;k<c.K();k++){
        M child[9]={};
        bool valid=true;
        for(int b=3;b<c.m;b++){
            const M *row=f.at[0][b]->image[k];
            for(int p=0;p<c.A;p++)child[b]|=row[p];
            if(!child[b]){valid=false;break;}
        }
        if(!valid)continue;
        for(int p=0;p<c.A;p++){
            for(int b=0;b<3;b++)child[b]=f.at[0][b]->image[k][p];
            if(!child[0]||!child[1]||!child[2])continue;
            if(r.edges==CAP){r.cap=true;return r;}
            ++r.edges;r.depth=max(r.depth,1);
            Mask allow{~0ull,~0ull,~0ull};
            for(int b=0;b<c.m;b++)allow.meet(f.possible(f.at[1][b],child[b]));
            if(f.visit(1,child,allow,r)){r.ok=true;return r;}
            if(r.cap)return r;
        }
    }
    return r;
}

// Second traversal: enumerate all forward emissions. Only the three split
// singleton ranks drive the digit loop. Six separate panel domains are
// checked in reverse order. No inverse columns, packed plans or shared DFS.
struct Split {
    int8_t letter[82][192][30];
    Mask legal[82][30];
    M entry[82][192];
    void build(const Rule &c,const Vec &cols){
        for(int y=0;y<c.N;y++){
            fill_n(legal[y],c.A,Mask{});
            fill_n(entry[y],c.K(),0u);
            for(int k=0;k<c.K();k++)fill_n(letter[y][k],c.A,-1);
        }
        for(int p=0;p<c.A;p++)for(int x=0;x<c.A;x++)for(int k=0;k<c.K();k++){
            int y=c.emit(cols,p,x,k);
            assert(letter[y][k][p]<0);
            letter[y][k][p]=x;
            legal[y][p].add(k);
            entry[y][k]|=M(1)<<x;
        }
    }
    bool go(const Rule &c,Test &r,int t,int i,int j,int h,const M *other)const{
        auto a=c.y[0][t],b=c.y[1][t],d=c.y[2][t];
        for(int w=2;w>=0;--w){
            auto options=legal[a][i].v[w]&legal[b][j].v[w]&legal[d][h].v[w];
            while(options){
                int k=w*64+__builtin_ctzll(options);
                options&=options-1;
                M z[9];
                bool ok=true;
                for(int u=c.m-1;u>=3;u--){
                    int y=c.y[u][t];
                    M next=t?0:entry[y][k];
                    if(t){
                        auto l=letter[y][k];
                        for(M prev=other[u];prev;prev&=prev-1){
                            int x=l[__builtin_ctz(prev)];
                            if(x>=0)next|=M(1)<<x;
                        }
                    }
                    if(!next){ok=false;break;}
                    z[u]=next;
                }
                if(!ok)continue;
                if(r.edges==CAP){r.cap=true;return false;}
                r.edges++;r.depth=max(r.depth,t+1);
                if(t+1==c.L)return true;
                if(go(c,r,t+1,letter[a][k][i],letter[b][k][j],letter[d][k][h],z))return true;
                if(r.cap)return false;
            }
        }
        return false;
    }
    Test check(const Rule &c)const{
        Test r;
        for(int p=c.A-1;p>=0;p--){
            if(go(c,r,0,p,p,p,nullptr)){r.ok=true;break;}
            if(r.cap)break;
        }
        return r;
    }
};

struct Engine {
    Automaton f;
    Split alt;
    void prepare(const Rule &c,const Vec &cols){
        f.build(c,cols,false);
        alt.build(c,cols);
    }
    pair<Test,Test> solve(const Rule &c){
        auto a=first(f,c), b=alt.check(c);
        if(!a.cap && !b.cap){
            assert(a.status()==b.status() && a.depth==b.depth);
            if(!a.ok)assert(a.edges==b.edges);
        }
        return {a,b};
    }
};

void tiny_split(Engine &engine) {
    Rule c;
    c.A=2;c.N=3;c.m=4;c.L=2;
    int passed=0,n=0;
    for(int a=0;a<6;a++)for(int b=0;b<6;b++){
        for(int p=0;p<2;p++){
            int i=p?b:a;
            c.Q[p][0]=i%3;
            c.Q[p][1]=(i%3+1+i/3)%3;
            c.Q[p][2]=3-c.Q[p][0]-c.Q[p][1];
        }
        c.invert();
        for(int u=0;u<3;u++)for(int v=0;v<3;v++)if(u!=v){
            Vec cols{uint8_t(u),uint8_t(v)};
            engine.prepare(c,cols);
            bool gold[6561]={};
            for(int k=0;k<6;k++)for(int h=0;h<6;h++)for(int letters=0;letters<1024;letters++){
                int z=0;
                for(int j=0;j<4;j++){
                    int p=letters>>(j<3?8:9)&1,x=letters>>(2*j)&1,y=letters>>(2*j+1)&1;
                    z=z*9+3*c.emit(cols,p,x,k)+c.emit(cols,x,y,h);
                }
                gold[z]=true;
            }
            for(int z=0;z<6561;z++){
                int q=z;
                for(int p=3;p>=0;p--)for(int t=1;t>=0;t--){c.y[p][t]=q%3;q/=3;}
                auto [x,y]=engine.solve(c);
                assert(x.ok==gold[z] && y.ok==gold[z]);
                passed+=x.ok;n++;
            }
        }
    }
    assert(passed && passed<n);
    cerr<<"split decisions "<<n<<" feasible "<<passed<<"\n";
}

int main(int argc,char **argv){
    assert(argc>=2);
    auto begin=Clock::now();
    auto elapsed=[&](){return chrono::duration<double>(Clock::now()-begin).count();};
    auto engine=make_unique<Engine>();
    string mode=argv[1];
    if(mode=="tiny"){tiny_split(*engine);return 0;}
    assert(argc>=3);
    auto en=menu(27,argv[2]),fi=menu(30,argv[2]);
    int count=0; Rule c;
    c.L=12;
    while(c.read()){
        if(mode=="plant"){
            for(int q=0;q<2;q++){
                Vec cols(c.A); for(auto &x:cols){int n;cin>>n;x=n;}
                c.read_y(12);
                engine->prepare(c,cols);
                auto [a,b]=engine->solve(c);
                assert(a.ok && b.ok);
                cout<<c.id<<' '<<q<<' '<<a.edges<<' '<<b.edges<<'\n';
            }
            continue;
        }
        assert(argc==4);
        c.read_y(12);
        auto &vec=c.A==27?en:fi;
        for(int j=stoi(argv[3]);j<int(vec.size());j+=2){
            if(elapsed()>715){cerr<<"stop at "<<count<<" time "<<elapsed()<<"\n";return 0;}
            engine->prepare(c,vec[j]);
            auto [a,b]=engine->solve(c);
            cout<<c.id<<' '<<j<<' '<<a.status()<<' '<<a.depth<<' '<<a.edges<<' '
                <<b.status()<<' '<<b.depth<<' '<<b.edges<<'\n';
            count++;
        }
        cout.flush();cerr<<count<<" done, table "<<c.id<<" time "<<elapsed()<<"\n";
    }
    cerr<<"completed "<<count<<" in "<<elapsed()<<" s\n";
}
