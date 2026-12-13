#define ORDER_LIB
#include "orders.cpp"
int main(){
    Book b(0);vector<Masks> m;
    for(int r=0;r<50;r++)m.push_back(possible(b.runs[r][0],b.lengths[r]));
    for(auto &x:eyes()){
        auto g=group(x);
        vector<int> h(x.size()+1);
        for(auto &a:m)for(int p=0;p+int(x.size())<=int(a.size());p++)
            h[viaLetters(g,a.data()+p)]++;
        cout<<x.size()<<" ";
        for(int i=0;i<24;i++)cout<<h[i]<<" ";
        cout<<endl;
    }
}
