#include "replay.cpp"
extern "C" void mark(const Byte *deck,const Byte *w,int prev,const Byte *book,int n,Byte *results){
    Test test(deck,w,prev);
    for(int i=0;i<n;i++){
        int reason=test.classify(book+i);
        results[i]=reason==64?32:reason%32;
    }
}
