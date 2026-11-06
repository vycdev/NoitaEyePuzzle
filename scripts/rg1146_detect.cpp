// Public copy-pattern detector used only to preserve strict null constraints.
// One thread. Output: body i,j, start/end i, start/end j.
#include <algorithm>
#include <array>
extern "C" int rg1146_detect(const int* symbols, const int* sizes, int* output, int capacity) {
    int base[9]={},excluded[9]={},count=0;
    for(int b=1;b<9;b++) base[b]=base[b-1]+sizes[b-1];
    for(int b=1;b<9;b++) for(int a=0;a<b;a++) {
        int shared=0;
        while(shared<std::min(sizes[a],sizes[b]) && symbols[base[a]+shared]==symbols[base[b]+shared]) shared++;
        excluded[b]=std::max(excluded[b],shared);
    }
    for(int a=0;a<9;a++) for(int b=a+1;b<9;b++) {
        for(int shift=1-sizes[a];shift<sizes[b];shift++) {
            int begin=std::max(excluded[a],excluded[b]-shift);
            int limit=std::min(sizes[a],sizes[b]-shift);
            for(int start=begin;start+24<=limit;start++) {
                std::array<int,83> forward,backward;forward.fill(-1);backward.fill(-1);
                int end=start,distinct=0,equal=0;
                for(;end<limit;end++) {
                    int x=symbols[base[a]+end],y=symbols[base[b]+end+shift];
                    if((forward[x]>=0 && forward[x]!=y)||(backward[y]>=0 && backward[y]!=x)) break;
                    distinct += forward[x]<0;equal += x==y;forward[x]=y;backward[y]=x;
                }
                int length=end-start;
                if(length<24 || length-distinct<3 || equal*4>length) continue;
                if(start>begin) {
                    int x=symbols[base[a]+start-1],y=symbols[base[b]+start+shift-1];
                    if((forward[x]<0||forward[x]==y)&&(backward[y]<0||backward[y]==x)) continue;
                }
                if(count==capacity) return -1;
                int* row=output+6*count++;
                row[0]=a;row[1]=b;row[2]=start;row[3]=end;row[4]=start+shift;row[5]=end+shift;
            }
        }
    }
    return count;
}
