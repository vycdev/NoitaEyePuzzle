#define W675_NO_MAIN
#include "walk.cpp"

int main(int argc,char **argv){
    assert(argc==3);
    replay=string(argv[2])=="physical";
    auto start=chrono::steady_clock::now();
    ifstream in(argv[1]);
    auto card=[&](){int x;in>>x;assert(in&&x>=0&&x<83);return Card(x);};
    Deck I,D;
    iota(I.begin(),I.end(),0);
    for(auto &x:D)x=card();
    vector<Word> obs;
    for(int i=0;i<9;++i){
        int n;in>>n; Word ct(n);for(auto &v:ct)v=card();
        assert(ct.front()==D[74+i]);
        obs.push_back(ct);
    }
    for(auto initial:{D,I})for(int f=0;f<4;++f)for(auto ct:obs){
        auto d=initial;
        int j=find(d.begin(),d.end(),ct[0])-d.begin();
        if(f==2)swap(d[0],d[j]);
        if(f==3)for(int a=0;a<83;++a)d[a]=initial[(a+j)%83];
        if(f!=1)ct.erase(ct.begin());
        packet.emplace_back(d,ct);
    }
    string tag;
    int mode,n,nr,banks=0,plants=0;
    U safe=0,total=0,keycheck=0;
    while(in>>tag>>mode>>n>>nr){
        assert(mode==0&&nr==9&&(n==27||n==30));
        Key k;
        k.n=n;
        for(int a=0;a<n;++a)for(auto &v:k.q[a])v=card();
        k.prep();
        Word base(n);for(auto &v:base)v=card();
        bool site[83]={};
        for(int r:base){assert(!site[r]);site[r]=true;}
        bool good[30][83]={};
        for(int a=0;a<n;++a)for(int r:base){
            if(!replay)good[a][r]=!site[k.inv[a][r]];
            else{
                good[a][r]=true;
                for(int s:base)if(k.q[a][s]==r)good[a][r]=false;
            }
        }
        string family=(tag.find("_mix_")!=string::npos||tag.find("_plain_")!=string::npos)?
            (tag.find("_class")!=string::npos?"legalClass":"legalNear"):
            (tag.find("_near")!=string::npos?"rawNear":"rawClass");
        for(int typ=0;typ<8;++typ){
            string group=family+"_"+to_string(typ);
            auto &summary=stats[group];
            string id=tag+"_"+to_string(typ);
            Word p(n);for(auto &v:p)v=card();
            Word rev(n);
            for(int i=0;i<n;++i){assert(p[i]<n);rev[p[i]]=i;}
            for(int u=1;u<n;++u){
                if(gcd(u,n)!=1)continue;
                int iv=1;
                while((u*iv)%n!=1)iv++;
                for(int v=0;v<n;++v){
                    Word r(n);
                    if(!replay)for(int a=0;a<n;++a)r[a]=base[(u*p[a]+v)%n];
                    else for(int j=0;j<n;++j)r[rev[((j+n-v)*iv)%n]]=base[j];
                    bool ok=true;
                    for(int a=0;a<n;++a){
                        ok&=good[a][r[a]];
                        keycheck=keycheck*257+r[a];
                    }
                    total++;safe+=ok;
                    if(u==n-1&&v==n-1){
                        assert(!controls(k,D,r,false,0));plants++;
                    }
                    apply(k,summary,r,false,id,u,v);
                }
            }
        }
        banks++;
    }
    assert(in.eof()&&banks==1496);
    cout<<"group settings trials nodes ambiguous forks extra paths multiple caps best joint checksum tag u v trial_index histogram\n";
    for(auto &p:stats){assert(!p.second.ambiguous);p.second.report(p.first);}
    cerr<<"plants "<<plants<<" banks "<<banks<<" safe "<<safe<<" total "<<total<<" keycheck "<<keycheck<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
