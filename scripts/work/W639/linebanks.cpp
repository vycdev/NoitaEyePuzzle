#include "linebanks.hpp"
int main(int argc,char **argv){
    assert(argc==2);auto start=Clock::now();
    load();tests();int index=stoi(argv[1]);auto &book=books[index];
    auto &y=panel[4];assert(y.size()==135);
    ifstream in(index?"generated/work_W639/lines":"generated/work_W639/enlines");
    ofstream out("results/work/W639/linebanks"+book.lang+".tsv");
    out<<"lang dir starts local_pass hits runo start complete seconds\n";
    int cnt[2]={},local[2]={},r0[2]={},s0[2]={-1,-1};
    bool cap=false;
    for(int r=0;r<50 && !(r0[0]&&r0[1]) && !cap;r++){
        vector<Word> words;
        for(auto &w:book.runs[r])words.emplace_back(w,y);
        int n,p=0,length=0;in>>n;vector<Line> lines;
        for(int j=0;j<n;j++){
            int k;in>>k;assert(in && k>0);
            lines.emplace_back(length,k,words.data()+p);
            length=lines.back().end;p+=k;
        }
        assert(p==int(words.size()));
        int j=0;
        for(int s=0;s+int(y.size())<=length && !(r0[0]&&r0[1]);s++){
            if(s%100==0 && chrono::duration<double>(Clock::now()-start).count()>=900){cap=true;break;}
            while(lines[j].end<=s)j++;
            vector<Var> vars;bool valid=true;
            // Full visible lines first, minimizing work on clipped ends.
            int end=j;while(lines[end].end<s+int(y.size()))end++;
            for(int k=j+1;k<end;k++)if(!lines[k].domains(s,y,vars)){valid=false;break;}
            if(valid)valid=lines[j].domains(s,y,vars) && (j==end || lines[end].domains(s,y,vars));
            for(int d:{0,1})if(!r0[d]){
                cnt[d]++;
                if(valid){
                    local[d]++;
                    if(Solver(y,vars,d).solve()){r0[d]=r+1;s0[d]=s;}
                }
            }
        }
        if(r%5==0)cerr<<book.lang<<" "<<r+1<<" "<<cnt[0]<<" "<<local[0]<<" "<<chrono::duration<double>(Clock::now()-start).count()<<" seconds\n";
    }
    for(int d:{0,1})out<<book.lang<<" "<<arms[d]<<" "<<cnt[d]<<" "<<local[d]<<" "<<bool(r0[d])<<" "
        <<r0[d]<<" "<<s0[d]<<" "<<(!cap || bool(r0[d]))<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
}
