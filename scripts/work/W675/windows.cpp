#define W675_LIBRARY
#include "walk.cpp"

struct Window{
    Msg msg;
    int panel,index,cut,rev;
    Window(Deck d,Word w,int p,int i,int k,int r):msg(d,w),panel(p),index(i),cut(k),rev(r){}
};
Word slice(const Word &text,int i,bool rev,bool other){
    Word out;
    if(other){
        for(int j=0;j<64;j++)out.push_back(text[i+(rev?-j:j)]);
    }else{
        int start=rev?i-63:i;
        out.assign(text.begin()+start,text.begin()+start+64);
        if(rev)reverse(out.begin(),out.end());
    }
    return out;
}
vector<Window> windows(const vector<Word> &obs,Deck base,int rev,bool physical){
    vector<Window> result;
    for(int k=0;k<83;k++){
        Deck d=base;
        if(!physical)rotate(d.begin(),d.begin()+k,d.end());
        else for(int j=0;j<83;++j)d[j]=base[(j+k)%83];
        for(int p=0;p<9;++p){
            int end=obs[p].size()-64;
            for(int z=0;z<=end;z++){
                int i=z+rev*63;
                result.emplace_back(d,slice(obs[p],i,rev,physical),p,i,k,rev);
            }
        }
    }
    return result;
}
void control(const Key &key,const Window &w,bool physical){
    Word pt;
    for(int j=0;j<64;++j)pt.push_back((19+7*j)%key.n);
    Word line(w.index+65,0);
    auto ct=key.encode(w.msg.initial,pt);
    for(int i=0;i<64;i++)line[w.index+(w.rev?-i:i)]=ct[i];
    Msg m(w.msg.initial,slice(line,w.index,w.rev,physical));
    Traversal a(key,m);
    auto v=a(physical);
    assert(v.full&&!v.capped&&find(a.complete.begin(),a.complete.end(),pt)!=a.complete.end());
}
int main(int argc,char **argv){
    assert(argc==4);
    bool physical=string(argv[3])=="physical";
    auto start=chrono::steady_clock::now();
    Deck D,I;
    iota(I.begin(),I.end(),0);
    vector<Word> messages;
    vector<vector<Window>> tests;
    map<string,Summary> stats;
    int banks=0,plants=0;
    for(int file=1;file<=2;++file){
        ifstream in(argv[file]);
        auto card=[&](){int x;in>>x;assert(in&&x>=0&&x<83);return Card(x);};
        Deck initial;
        for(auto &x:initial)x=card();
        vector<Word> obs;
        for(int p=0;p<9;++p){
            int n;in>>n; Word ct(n);for(auto &v:ct)v=card();
            assert(ct[0]==initial[74+p]);
            obs.push_back(ct);
        }
        if(file==1){
            D=initial;messages=obs;
            for(auto base:{D,I})for(int rev:{0,1})tests.push_back(windows(obs,base,rev,physical));
        }else assert(D==initial&&obs==messages);
        int mode,n,rows;
        string tag;
        while(in>>tag>>mode>>n>>rows){
            assert(!mode&&rows==1&&(n==27||n==30));
            Key key;
            key.n=n;
            for(int a=0;a<n;++a)for(auto &v:key.q[a])v=card();
            key.prep();
            Word read(n);for(auto &v:read)v=card();
            key.sites(read,false);
            string label=file==1?"base":"legal";
            for(int j=0;j<4;++j){
                auto &group=tests[j];
                auto &s=stats[label+(j<2?"_D":"_I")+(j%2?"_rev":"_fwd")];
                auto &c16=stats["subset_c16"];
                control(key,group[(banks*101+j)%group.size()],physical);plants++;
                for(auto &w:group){
                    Traversal decoder(key,w.msg);
                    auto v=decoder(physical);
                    s.add(v,w.panel,tag,w.index,w.cut);
                    s.settings++;
                    if(w.index==16&&!w.rev&&!w.cut){
                        c16.add(v,w.panel,tag+(j==0?"_D":"_I"),w.index,w.cut);
                        c16.settings++;
                    }
                    if(v.full){
                        for(auto &p:decoder.complete){
                            cerr<<"FULL "<<tag<<" "<<j<<" "<<w.panel<<" "<<w.index<<" "<<w.cut<<" ";
                            for(int a:p)cerr<<a<<",";
                            cerr<<"\n";
                        }
                        return 3;
                    }
                }
            }
            banks++;
        }
        assert(in.eof());
    }
    assert(banks==2284);
    cout<<"group settings trials nodes ambiguous forks extra paths multiple caps best unused checksum tag start cut panel histogram\n";
    for(auto &kv:stats)kv.second.report(kv.first);
    cerr<<"plants "<<plants<<" banks "<<banks<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
