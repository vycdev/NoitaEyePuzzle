#define W610_PARTIAL
#ifdef W610_MEMO
#include "memo.cpp"
using Solver=Memo;
#else
#include "conditional.cpp"
using Solver=Conditional;
#endif
int main(int argc,char** argv){
    assert(argc==3);
    string mode=argv[1];
    elapsed_limit=stod(argv[2]);
    controls();
    ifstream packets(root+"packets"),books(root+"books");
    vector<Query> queries;
    for(int p=0;p<9;++p){string s; packets>>s;queries.emplace_back(p,s);}
    vector<Sets> src;
    for(int r=0;r<100;++r){
        Book b=readrun(books);Sets s;
        for(auto& l:b)for(auto& w:l)for(int j=0;j<int(w.size());++j)
            s.push_back((1u<<(w[j]-65))|(1u<<(w[w.size()-1-j]-65)));
        src.push_back(s);
    }
    vector<array<int,3>> jobs;
#ifdef W610_MEMO
    assert(mode=="replay");
    jobs.push_back({1,3,1});
#else
    if(mode=="tail"){
        for(int p:{8,7,6,5,4,2,1})for(int rev:{0,1})jobs.push_back({1,p,rev});
    }else{
        assert(mode=="resume");
        jobs.push_back({0,6,1});
        for(int p:{7,8})for(int rev:{0,1})jobs.push_back({0,p,rev});
    }
#endif
    ofstream out("results/work/W610/"+mode+".tsv");
    out<<"lang\tpanel\treverse\tcompleted_runos\tstatus\tvisits"<<endl;
    for(auto [h,p,rev]:jobs){
        int status=0,r=0;Solver check;
        try{
            for(;r<50;++r){
                if(elapsed()>elapsed_limit)throw Timeout{};
                if(check.test(src[50*h+r],queries[p].y,6,rev)){status=1;++r;break;}
            }
#ifndef W610_MEMO
        }catch(Cap&){status=2;
#endif
        }catch(Timeout&){status=3;}
#ifdef W610_MEMO
        auto calls=check.calls;
#else
        auto calls=check.nodes;
#endif
        out<<h<<'\t'<<p<<'\t'<<rev<<'\t'<<r<<'\t'<<status<<'\t'<<calls<<endl;
        cerr<<mode<<" "<<p<<" "<<rev<<" "<<status<<" "<<elapsed()<<"s\n";
        if(status==3)return 0;
    }
}
