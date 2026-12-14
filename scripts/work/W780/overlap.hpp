// Largest connected group of qualifying maximal isomorphs, less one.
int excess(int p,int q,int offset) {
    int a=max(21,21-offset);
    int end=min(len[p],len[q]-offset);
    int countX[83]={}, countY[83]={}, to[83]={}, from[83]={};
    int repeats=0,literal=0;
    int group=0,last=0,peak=0,prevEnd=a-1;
    for (int b=a;b<=end+1;b++) {
        int x=-1,y=-1;
        if (b<=end) {x=ct[p][b]; y=ct[q][b+offset];}
        auto conflict=[&](){return (countX[x] && to[x]!=y)||(countY[y] && from[y]!=x);};
        if (b>end || conflict()) {
            int w=b-a;
            if (w>=24 && repeats>=3 && 4*literal<=w) {
                group=(a<last ? group+1 : 1);
                last=b;
                peak=max(group,peak);
            }
            if (b>end) break;
            do {
                int i=ct[p][a],j=ct[q][a+offset];
                repeats-=--countX[i]>0;
                --countY[j];
                literal-=i==j;
                ++a;
            } while (conflict());
        }
        repeats+=countX[x]++>0;
        ++countY[y];
        to[x]=y; from[y]=x;
        literal+=x==y;
    }
    return max(0,peak-1);
}
