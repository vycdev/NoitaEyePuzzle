// Replay the full secondary calibration with the primary jump algorithm.
// This file does not use any of window.cpp's occurrence cutoffs or stamps.
#define main archived_scan
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wreturn-type"
#include "scan.cpp"
#pragma clang diagnostic pop
#undef main
int main() {
    int t;
    cin>>t;
    vector<int> tape(2*H+1);
    tape[0]=t;
    for(int k=1;k<=2*H;k++) tape[k]=int(ll(G)*tape[k-1]%P);
    auto h=hits(tape,83,P);
    for(int c:{82,83}) {
        vector<int> n74(H),n82(H);
        for(int start=1;start<2*H;start++) {
            auto m=jump(h,start,min(start+H,2*H),83,c);
            if(m.at[74]>H) ++n74[2*H-m.at[74]];
            if(m.at[82]>H) ++n82[2*H-m.at[82]];
        }
        for(int a:{74,82}) {
            cout<<c<<"/"<<a;
            for(int i=0;i<H;i++) {
                int count=a==74?n74[i]:n82[i];
                if(count) cout<<" "<<i<<" "<<count;
            }
            cout<<"\n";
        }
    }
}
