#include "practice.h"

// Count the eligible pairs by gaps between occurrences of the same symbol.
int repeat(const Nine& rows){
    int total=0;
    for(auto& row:rows){
        int last[83],prev[137];fill_n(last,83,-1);
        for(int i=51;i<int(row.size());i++){
            int g=row[i];
            for(int j=last[g];j>=51 && j>=i-12;j=prev[j])total+=!((i-j)%2);
            prev[i]=last[g];
            last[g]=i;
        }
    }
    return total;
}
int main(int argc,char** argv){
    assert(argc==7);
    int A=stoi(argv[1]),n=stoi(argv[2]),target=stoi(argv[3]),fixed=stoi(argv[4]);
    Stream stream(stoull(argv[5])),edit(stoull(argv[6]));
    Bases B;read_exact(B);
    int count[8]{},legals[8]{},edited=0;
    for(int i=0;i<8;i++)cin>>count[i]>>legals[i];
    assert(getchar()=='\n');
    for(int j=0;j<n;j++){
        Draw a;
        a.read(A);
        for(auto& row:a.text)for(int t=51;t<int(row.size());t++){
            bool forbid[30]{};
            for(int i=t-2;i>=max(51,t-12);i-=2)forbid[row[i]]=true;
            if(forbid[row[t]] && (edit.gen()&3)){
                uint64_t k=A,y;
                do{y=edit.gen();}while(y<(-k)%k || forbid[y%k]);
                row[t]=y%k;
                edited++;
            }
        }
        for(int q=0;q<2;q++){
            a.load(q);
            for(int f:{1,3})for(int b:{0,1}){
                int cell=4*q+f-1+b;
                int &i=count[cell];
                if(i==target)continue;
                Rule rule=choose(b,f,i,fixed);
                if(!rule.legal(a,B))continue;
                auto pi=rule.mapping(a,B,stream);
                auto rows=rule.simulate(a,B,pi);
                int g=repeat(rows),g2=0;
                for(auto& row:rows)for(int d=2;d<=12;d+=2)
                    for(int t=51;t+d<int(row.size());t++)g2+=row[t]==row[t+d];
                assert(g==g2);
                bool keep=legals[cell]++<target;
                if(g==45 || keep){
                    if(i<100)rule.replay(a,B,pi,rows);
                    putchar(cell);putchar(keep);putchar(i%4);
                    emit_counts(rows,B);
                }
                i+=g==45;
            }
        }
    }
    assert(getchar()==EOF);
    for(int i=0;i<8;i++)cerr<<count[i]<<" "<<legals[i]<<" ";
    cerr<<edited<<"\n";
}
