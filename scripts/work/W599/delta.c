/* Propagate state differences relative to a clean trajectory.
   The readout sign is the direction from input to output, including in decode. */
#include <stdint.h>
#include <assert.h>

typedef int64_t Count;
static inline int mod(int a) { return (a+83*200)%83; }

void sweep(int n, const int *h, int sign, int output_feedback, int maxdelta,
           Count *counts, Count *changed, Count *merged, int *events) {
    int event = 0;
    for (int i=0; i<n; i++) {
        for (int t=1; t<=maxdelta; t++) {
            counts[0]++;
            counts[1]+=n-i-1;
            int a=0,b=0,c=0,d=t;
            int first=0, seen=0;
            for (int j=i+1; j<n; j++) {
                int mask = mod(a+h[j+1]*c+h[j+2]*b+b*c);
                int y = mod(sign*mask);
                int e = mod(a+(output_feedback?y:0)+d*(2*h[j+3]+d));
                if (y) {
                    seen++;
                    changed[j-i]++;
                }
                a=b; b=c; c=d; d=e;
                if (!(a|b|c|d)) {
                    assert(output_feedback && sign==-1 && j-i>=4);
                    first=j-i;
                    merged[first]++;
                    events[event++]=i;
                    events[event++]=t;
                    events[event++]=first;
                    break;
                }
            }
            counts[2]+=seen;
            if (i+4<n) {
                counts[3]++;
                counts[4]+=!seen;
                int early = output_feedback && sign==-1 && mod(2*h[i+4]+t)==0
                            && h[i+3]==0 && h[i+5]==0;
                assert((first==4)==early);
            }
        }
    }
    events[event]=-1;
}
