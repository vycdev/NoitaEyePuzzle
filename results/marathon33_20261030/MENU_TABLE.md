|ID / persona|Exact rule|New? / nearest prior|Mechanical / static naming / deduced bits|
|---|---|---|---|
|D_BATCH_SUM / Double-entry bookkeeper closing batches|Emit D[2a+(t mod2)]. After each4th input apply T_sum(batch) on the right, a fixed keyed permutation separately inside both41-site parity banks; site82 fixed. No other update.|True / IM13-PD; IM23-DB8; IM31-WB|413.899301 / 413.899301 / 0|
|R_BATCH_SUM / Double-entry bookkeeper closing batches|Emit L[2*((a+q) mod41)+(t mod2)]. On each4th input q<-q+sum(batch) mod41. q0=0; no persistent permutation.|True / IM13-SC; IM13-PD; IM30-LOCK_RESERVOIR|0.000000 / 413.899301 / 0|
|D_BATCH_NET / Double-entry bookkeeper closing batches|D_BATCH_SUM, but select T by sum((-1)^j*(a_j+1)) mod41, j0..3.|True / IM31-PIPE_ALT; IM13-PD|413.899301 / 413.899301 / 0|
|R_BATCH_COUNTS / Double-entry bookkeeper closing batches|R_BATCH_SUM, but q adds the count of batch letters whose public rank is even.|False / IM19-GC4; IM13-SC|0.000000 / 413.899301 / 0|
|R_BATCH_XOR / Music engraver of da capo and first/second endings|Emit L[2*P_q(a)+(t mod2)], where P1 swaps neighboring reader addresses, fixes the last if odd, and P0=I. At each4th input q<-q XOR XOR_j(a_j mod2). q0=0.|True / IM19-BP4; IM13-PD; IM19-CY4|0.000000 / 413.899301 / 0|
|D_BATCH_REPEAT / Music engraver of da capo and first/second endings|D_BATCH_SUM, but T is selected by the six within-batch equality bits in lexicographic pair order, interpreted mod41.|True / IM23-EQ8; IM22-EF4|413.899301 / 413.899301 / 0|
|R_BATCH_ENDING / Music engraver of da capo and first/second endings|R_BATCH_XOR, but toggle iff first and fourth batch letters agree.|False / IM19-CY4; IM13-PD|0.000000 / 413.899301 / 0|
|D_BATCH_REPRISE / Music engraver of da capo and first/second endings|D_BATCH_SUM, but T is selected by (a0+a3-a1-a2) mod41.|False / IM31-PIPE_ENDPOINT; IM31-PIPE_ALT|413.899301 / 413.899301 / 0|
|D_BATCH_MESH / Synchromesh gearbox fitter|D_BATCH_SUM, but T is selected by sum(a_j*a_(j+1 mod4)) mod41.|True / IM23-CW8; IM13-PD|413.899301 / 413.899301 / 0|
|D_BATCH_RATIO / Synchromesh gearbox fitter|D_BATCH_SUM, but T is selected by product(a_j+1) mod41.|False / IM23-LQ8; IM13-PD|413.899301 / 413.899301 / 0|
|R_BATCH_NEUTRAL / Synchromesh gearbox fitter|R_BATCH_SUM, but q adds0 when batch sum mod41=0, otherwise1.|False / IM14-EB; IM13-SC|0.000000 / 413.899301 / 0|
|D_BATCH_LATCH / Synchromesh gearbox fitter|D_BATCH_SUM, but hold T=I when the batch has fewer than3 distinct letters, otherwise use T_sum.|False / IM14-EB; IM31-DARK_DRY|413.899301 / 413.899301 / 0|
|R_BATCH_MOMENT / Tide-predicting machine operator|Emit L[2*((a+q) mod41)+(t mod2)]. At each4th input q<-q+a0+2a1+2a2+a3 mod41; q0=0.|True / IM13-CS; IM31-PIPE_ALT; IM13-PD|0.000000 / 413.899301 / 0|
|D_BATCH_AREA / Tide-predicting machine operator|D_BATCH_SUM, but T is selected by a0*a2-a1*a3 mod41.|True / IM23-CW8; IM13-PD|413.899301 / 413.899301 / 0|
|R_BATCH_CURVATURE / Tide-predicting machine operator|R_BATCH_SUM, but q adds a0-3a1+3a2-a3 mod41.|False / IM31-PIPE_ALT; IM13-CS|0.000000 / 413.899301 / 0|
|D_BATCH_RANGE / Tide-predicting machine operator|D_BATCH_SUM, but T is selected by max(batch)-min(batch).|False / IM31-SORT_WINDOW; IM13-PD|413.899301 / 413.899301 / 0|
