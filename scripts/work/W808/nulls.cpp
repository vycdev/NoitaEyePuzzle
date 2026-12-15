#include "walk.h"

int main(int argc,char** argv){
    assert(argc==4);
    int n=stoi(argv[1]);
    Stream head(stoull(argv[2])),body(stoull(argv[3]));
    Bases base;read_exact(base);
    Nine rows=read_nine(0);
    assert(getchar()==EOF);
    emit_counts(rows,base);
    for(int i=0;i<n;i++){
        auto pi=head.random(74);
        Bases B;
        for(int b=0;b<2;b++)for(int j=0;j<N;j++)B[b][j]=base[b][pi[j]];
        emit_counts(rows,B);
    }
    for(int i=0;i<n;i++){
        auto pi=body.random(83);
        Nine w=rows;
        for(auto& row:w)for(int j=1;j<int(row.size());j++)row[j]=pi[row[j]];
        emit_counts(w,base);
    }
    return 0;
}
