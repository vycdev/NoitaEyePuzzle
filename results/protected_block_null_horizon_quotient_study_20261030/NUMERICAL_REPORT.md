# Step506 numerical result

Overall verdict: **UNPOWERED**. Four excluded pilots, eight completed null endpoints; main production groups **0/16**, stopped by the frozen power gate. No unknown readable text appeared or was sought.

The finite mathematics concerns the iid uniform-index surrogate. The literal tagged null and floor-word nonlumpability counterexamples are separate.

|Carrier|N|Feasible P|Quotient states|Lifts/q|Full components|Completion products|Distinct packets|Stationary TV from uniform distinct packets|
|---|---:|---:|---:|---:|---|---|---:|---:|
|N3_unequal|3|6|3|2|[6]|[6, 96]|108|0.555555555556|
|N3_zero|3|4|2|2|[4]|[0, 1]|1|0|
|N4_disconnected|4|2|2|1|[1, 1]|[1]|2|0.5|
|N4_empty|4|24|1|24|[24]|[36]|36|0|
|N5_fixed|5|18|3|6|[18]|[36]|108|0|
|N5_boundary|5|72|3|24|[72]|[2, 4]|8|0.166666666667|
|N6_unequal_lifts|6|360|3|120|[360]|[1, 16]|18|0.555555555556|
|N6_overlap|6|192|96|2|[192]|[2, 4]|336|0.107142857143|

Total feasible P across carriers: 678; quotient states: 113. Full/quotient maximum numerical difference: 2.65065747129e-13. Horizons0,1,2 also have exact rational P/quotient and cap3 packet checks; horizons16,2048,8192 have outward numerical enclosures.

|Carrier|TV to component quotient at2048|TV at8192|Packet TV at2048|Packet TV at8192|8192 total TV error upper|
|---|---:|---:|---:|---:|---:|
|N3_unequal|1.1990409e-14|4.7961635e-14|0|0|9.3170627e-10|
|N3_zero|5.3290705e-15|2.1316282e-14|0|0|1.396991e-09|
|N4_disconnected|0|0|0|0|4.6566839e-10|
|N4_empty|0|0|0|0|3.0269263e-09|
|N5_fixed|7.0721207e-14|2.8313463e-13|3.1225023e-17|6.2450045e-17|2.3286901e-09|
|N5_boundary|7.0776718e-14|2.8316238e-13|8.3266727e-17|8.3266727e-17|8.6147622e-09|
|N6_unequal_lifts|5.5233595e-14|2.2110092e-13|1.110223e-16|1.110223e-16|4.2142411e-08|
|N6_overlap|3.3341385e-15|1.348921e-14|3.469447e-18|8.3266727e-17|2.2585766e-08|

Values smaller than their error bounds are numerical agreement with the finite component target, not a strictly positive TV estimate. The disconnected carrier remains TV1/2 from its global uniform-P/packet target at every horizon. These are N3–N6 controls, not an N83 mixing certificate.

All positive tiny completion states have failure upper3*2^-1022 at cap100000, under ideal indices and under the enumerated iid floor-word fill law. This is a positive rational bound (log2 upper=-1020.4150375), not zero. EXACT's exp display underflows to0; NUMERICAL_CERTIFICATE supplies the outward interpretation. Zero-completion states have A_C=0 exactly. Maximum total TV enclosure: 4.21424106167e-08 <1e-6.

The fixed physical instrument compares h0 with the **pre-fill** reachable-component quotient target: its protected identity-image event has mass1 versus1/3. Sixteen fixed identity events have doubled exact target tail2/43046721. Its two packet-bearing protected sites realize that event. This tests an endpoint observation before success conditioning; successful-packet targets instead use A_C. The instrument does not assert mixing at either production horizon.

|Pilot trial|Language|h|Accepted|Must-fixed|Protected labels displaced|Repeated endpoint|Status|S2|E8|Six floor bits (P,E,O,C,N,T)|Joint|Closure bound|
|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|
|506000000|en|2048|76|0|36/78|False|OK|22|0.272727273|111111|True|[69,unbounded]|
|506000000|en|8192|319|0|39/78|False|OK|26|0.0384615385|111111|True|[69,unbounded]|
|506000001|fi|2048|11|0|14/83|False|OK|46|0.260869565|111111|True|[69,unbounded]|
|506000001|fi|8192|49|0|10/83|False|OK|43|0.279069767|111111|True|[69,unbounded]|
|506000002|fi|2048|128|0|23/66|False|OK|87|0.425287356|111110|False|[69,unbounded]|
|506000002|fi|8192|485|0|26/66|False|OK|84|0.44047619|111110|False|[69,unbounded]|
|506000007|en|2048|301|2|4/52|False|OK|63|0.523809524|111110|False|[69,unbounded]|
|506000007|en|8192|1181|2|5/52|False|OK|58|0.551724138|111110|False|[69,unbounded]|

Original H defines all constraints. Null H is independently redetected for endpoint measurement only. The8192 proposal stream extends the2048 prefix, including all self and rejected proposals. Fill starts at random-call offsets4096 and16384; the short fill and long proposal continuation overlap in tagged words. The receipt categories partition every horizon. No endpoint repeated within any pilot pair; caps0/8, invariant failures0/8.

|Endpoint|2048 hits/4|8192 hits/4|Mean8192−2048|Paired stratified bootstrap95 (exploratory n4)|Exact sign-flip p|Undefined draws/4000|
|---|---:|---:|---:|---|---:|---:|
|S2|—|—|-1.75|[-4.0, 0.5]|0.5|0|
|E8|—|—|-0.0432405209414|[-0.10953845005569142, 0.0230574081729899]|1|0|
|passages|4|4|0|[0.0, 0.0]|1|0|
|extras|4|4|0|[0.0, 0.0]|1|0|
|max_offsets|4|4|0|[0.0, 0.0]|1|0|
|closures|4|4|0|[0.0, 0.0]|1|0|
|noncommuting|4|4|0|[0.0, 0.0]|1|0|
|triangle_agreements|2|2|0|[0.0, 0.0]|1|0|
|joint|2|2|0|[0.0, 0.0]|1|0|

Predeclared meaningful changes: S2=8 returns, E8=.08, every marginal floor/joint rate=.25. Pilot within-language whole-group SD: S2=4.5, E8=0.131098821. Normal working80% detectable scales at n16: S2=4.06636034, E8=0.118465566. These are unstable four-group plug-in calculations, not guaranteed power.

The declared monotone Bernoulli rate-change working alternative needs 9 same-direction discordances at the two-sided Bonferroni9 alpha(.05/9). Power for a25-point change is 0.00746972043999; the80% detectable change is 0.6319943041. Every floor/joint endpoint inherits that discrete working-model limit. Observing zero pilot floor differences does not establish zero scatter or power against new rare discordances. E8 and the floor rates fail their prespecified scales, so the production comparison stops as UNPOWERED. No main paired16-group horizon estimate exists.

Pilot intervals use4000 shared whole-original resamples, preserving two EN and two FI draws per resample. Undefined E8 stays null and would invalidate that draw rather than becoming0; all4000 pilot draws here are defined. These exploratory pilot summaries are excluded from any main hypothesis test. The sign-flip test requires sign-exchangeability under its working null; fixed tagged trial schedules are not independent random samples from a proved target.

UNPOWERED does not mean NO_DETECTED_HORIZON_EFFECT or MIXED. Even a powered nonrejection would not establish connectivity, uniform completed packets, a valid Eye p-value, a393/228 regrade or recovery-gate credit.
