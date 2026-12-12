#include <vector>
using namespace std;
struct Location { int line,col; };
struct Token {int value; Location first,last;};
extern "C" void locate(const unsigned char *str,int n,int mode,int *counts){
    vector<Token> cells;
    cells.reserve(n);
    int line=0,col=0;
    for(int k=0;k<n;k++){
        if(str[k]==10){++line;col=0;continue;}
        Location pos{line,col++};
        if(mode && !cells.empty() && (cells.back().value&255)==str[k]){
            cells.back().value+=256;
            cells.back().last=pos;
        }else cells.push_back({str[k],pos,pos});
    }
    for(int i=0;i+37<=int(cells.size());i++){
        auto a=cells[i].first,b=cells[i+28].first;
        bool aligned=b.line==a.line+1 && b.col==a.col;
        bool inside=cells[i+8].last.line==a.line && cells[i+36].last.line==b.line;
        int bin=2*aligned+inside;
        ++counts[bin];
        bool ok=true;
        for(int j:{0,2,4,5,7,8})
            if(cells[i+j].value!=cells[i+28+j].value){ok=false;break;}
        if(ok)++counts[4+bin];
    }
}
