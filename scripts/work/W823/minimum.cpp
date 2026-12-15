#define W823_LIB
#include "shared.cpp"
// Only feasibility at a claimed budget is used. Already verified
// private lower bounds control the order and the early stopping test.
struct Case {
    int stop,dir;
    Text y;
    vector<vector<int>> idx;
    int which;
};
struct Trial {
    Meter meter;
    bool alt;
    int floor0,best,ceiling;
    I completed=0,skipped=0,improve=0,calls=0;
    template<class T> void run(T &solver,const Text &text,const vector<int>&idx,int lb){
        for(int i:idx){
            if(best<=lb){++skipped;continue;}
            if((completed&1023)==0)meter.tm.check();
            // The first successful budget becomes the new incumbent.
            // Certify its minimality on this start before moving on.
            int high=best-1;
            while(high>=lb){
                ++calls;
                if(!solver.run(text.data()+i,high))break;
                improve++;
                best=high--;
            }
            ++completed;
        }
    }
    void test(int length,vector<Case>&tasks,vector<Text>&books){
        map<int,Stream> streams;
        I total=0;
        for(auto &c:tasks) for(auto &idx:c.idx)total+=idx.size();
        for(int level=0;level<=ceiling;level++){
            int lower=max(floor0,level);
            if(lower>=best)break;
            for(auto &c:tasks){
                if(c.idx[level].empty())continue;
                streams.try_emplace(c.stop,alt,c.stop,length);
                Observation z(streams.at(c.stop),c.dir,c.y);
                auto &w=books[c.which];
                if(alt){Partition b(z,meter);run(b,w,c.idx[level],lower);}
                else {Choose a(z,meter);run(a,w,c.idx[level],lower);}
            }
            int certified=min(best,max(level+1,floor0));
            cout<<level<<' '<<certified<<' '<<best<<' '<<completed<<' '<<calls<<' '<<improve<<' '
                <<meter.nodes<<' '<<meter.steps<<' '<<total-completed<<' '<<seconds()<<endl;
        }
    }
};
int main(int argc,char **argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    assert(argc==2);
    int length,nb,nt,lo,hi;
    while(cin>>length>>nb>>nt>>lo>>hi){
        vector<Text> books(nb);
        for(auto &text:books){
            int size;cin>>size;text.resize(size);
            for(auto &v:text){int c;cin>>c;v=c;}
        }
        vector<Case> tasks(nt);
        for(auto &t:tasks){
            cin>>t.which>>t.stop>>t.dir;
            t.y.resize(length);
            for(auto &v:t.y){int c;cin>>c;v=c;}
            int m;cin>>m;
            t.idx.resize(hi+1);
            for(int j=0;j<m;j++){
                int k,bound;cin>>k>>bound;
                assert(k>=0 && k+length<=int(books[t.which].size()) && bound>=0);
                if(bound<=hi)t.idx[bound].push_back(k);
            }
        }
        assert(cin);
        Trial job{{{640}},string(argv[1])=="B",lo,hi+1,hi};
        try {job.test(length,tasks,books);}
        catch(runtime_error &e){cerr<<e.what()<<endl;return 2;}
        cout<<"end "<<job.best<<' '<<seconds()<<endl;
    }
    assert(cin.eof());
}
