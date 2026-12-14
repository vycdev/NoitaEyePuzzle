#define W675_PROOFS
#include "trie.cpp"
int main(int argc,char **argv){
    assert(argc==4);
    auto start=chrono::steady_clock::now();
    bool physical=string(argv[3])=="physical";
    iota(ident.begin(),ident.end(),0);
    toy(physical);
    ifstream in(argv[1]), prior(argv[2]);
    string header;
    getline(prior,header);
    auto card=[&](){int x;in>>x;assert(in&&x>=0&&x<83);return x;};
    string group,tag,deck,frame;
    int n,m,safe,total=0,controls=0;
    cout<<"group tag deck frame status calls cache_hits root_pins\n";
    while(in>>group>>tag>>deck>>frame>>n>>m>>safe){
        Product t;
        t.physical=physical;
        t.read.resize(n);for(auto &x:t.read)x=card();
        t.q.resize(m);for(auto &q:t.q)for(auto &x:q)x=card();
        vector<Word> panel;
        for(int j=0;j<9;j++){
            int length;in>>length;
            Word ct(length);for(auto &x:ct)x=card();
            panel.push_back(ct);
        }
        string g,name,d,f,early,late;
        int n1,n2;
        prior>>g>>name>>d>>f>>early>>n1>>late>>n2;
        assert(prior&&g==group&&name==tag&&d==deck&&f==frame);
        t.prep(safe);
        t.plant();
        if(early=="closed"){
            assert(t.solve(panel,12)=="closed");
            controls++;
        }
        if(late!="cap")continue;
        string status=t.solve(panel,140);
        cout<<group<<" "<<tag<<" "<<deck<<" "<<frame<<" "<<status<<" "<<t.visits<<" "<<t.hits<<" "<<t.root_size<<"\n";
        total++;
    }
    assert(in.eof()&&total==16&&controls==114);
    cerr<<"toy 4096 plants 282 closed_controls "<<controls<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
