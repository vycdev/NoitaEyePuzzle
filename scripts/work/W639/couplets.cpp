#include "linebanks.hpp"
// Additional exact test of the merge and of the local early rejection.
bool possible(const Line &l,int s,int n){
    int origin=l.begin-s;
    for(int j=0;j<l.k;j++){
        auto &w=l.w[j];
        int high=l.end-s-w.n;
        if(origin<=-w.n || high>=n)continue;
        int pos=origin;
        while(pos<=high && !w.allowed(pos))pos++;
        if(pos>high)return false;
    }
    return true;
}
void paired(){
    mt19937 gen(63911);
    for(int rep=0;rep<150;rep++){
        vector<string> a(1+gen()%2),b(1+gen()%3);
        int n=0;
        for(auto v:{&a,&b})for(auto &w:*v){
            w.resize(2+gen()%3);n+=w.size();
            for(char &x:w)x=65+gen()%4;
        }
        int s=gen()%2;V y(n-s-gen()%2);
        for(int &x:y)x=gen()%6;
        vector<Word> words;
        for(auto v:{&a,&b})for(auto &w:*v)words.emplace_back(w,y);
        Line l(0,words.size(),words.data());vector<Var> vars;
        a.insert(a.end(),b.begin(),b.end());
        bool local=l.domains(s,y,vars);
        assert(!local || possible(l,s,y.size()));
        for(int d:{0,1})assert((local && Solver(y,vars,d).solve())==brute(a,s,y,d));
    }
}
int main(int argc,char **argv){
    assert(argc==2 || argc==3 || argc==6);auto start=Clock::now(),deadline=start+chrono::seconds(argc>=3?stoi(argv[2]):900);
    load();tests();paired();
    int offset=stoi(argv[1]);auto &book=books[0];auto &y=panel[4];
    ifstream in("generated/work_W639/enlines");
    ofstream out("results/work/W639/couplets"+to_string(offset)+".tsv");
    out<<"pairing dir starts local_pass hits runo start status seconds\n";
    int cnt[2]={},local[2]={},r0[2]={},s0[2]={-1,-1};
    int resume=argc==6?stoi(argv[3]):0;
    int skipped=0;
    if(resume){
        cnt[0]=cnt[1]=stoi(argv[4]);
        local[0]=local[1]=stoi(argv[5]);
    }
    string status="complete";
    try{
        for(int r=0;r<50 && !(r0[0]&&r0[1]);r++){
            vector<Word> words;
            for(auto &w:book.runs[r])words.emplace_back(w,y);
            int n,p=0,length=0;in>>n;vector<Line> lines;
            for(int j=0;j<n;){
                int k;in>>k;j++;
                if(j>offset && j<n){int next;in>>next;k+=next;j++;}
                assert(in && k>0);lines.emplace_back(length,k,words.data()+p);
                length=lines.back().end;p+=k;
            }
            assert(p==int(words.size()));
            if(r<resume){skipped+=length-int(y.size())+1;continue;}
            if(r==resume && resume)assert(skipped==cnt[0]);
            int j=0;
            for(int s=0;s+int(y.size())<=length && !(r0[0]&&r0[1]);s++){
                if(s%2000==0)cerr<<"progress "<<r+1<<" "<<s<<endl;
                if(Clock::now()>=deadline)throw runtime_error("time");
                while(lines[j].end<=s)j++;
                vector<Var> vars;bool valid=true;
                int end=j;while(lines[end].end<s+int(y.size()))end++;
                for(int k=j;k<=end;k++)if(!possible(lines[k],s,y.size())){valid=false;break;}
                if(valid){
                    for(int k=j+1;k<end;k++)if(!lines[k].domains(s,y,vars)){valid=false;break;}
                }
                if(valid)valid=lines[j].domains(s,y,vars) && lines[end].domains(s,y,vars);
                assert(j!=end);
                for(int d:{0,1})if(!r0[d]){
                    bool hit=false;
                    if(valid){
                        Solver solver(y,vars,d);solver.deadline=deadline;
                        hit=solver.solve();local[d]++;
                    }
                    cnt[d]++;
                    if(hit){r0[d]=r+1;s0[d]=s;}
                }
            }
            cerr<<offset<<" "<<r+1<<" "<<cnt[0]<<" "<<local[0]<<" "<<cnt[1]<<" "<<local[1]<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds\n";
        }
    }catch(const runtime_error &e){status=e.what();}
    for(int d:{0,1})out<<offset<<" "<<arms[d]<<" "<<cnt[d]<<" "<<local[d]<<" "<<bool(r0[d])<<" "
        <<r0[d]<<" "<<s0[d]<<" "<<(r0[d]?"compatible":status)<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
}
