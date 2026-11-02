# Frozen profile before new-engine record timings

The existing code builds action tables at initialization, filters 4,900,320 affine/route labels, counts stable keyword completions with a memo, and enumerates full keywords with recursive callbacks. Each candidate clears face histories, repeats the first four keyword-independent emissions and reconstructs the encountered face path. This is the dominant per-word cost. Setup and label enumeration are packet costs; keyword enumeration and decoding are intertwined in the old leaf callback. Stage1 measurements separate enumeration-only from the combined loop; these are diagnostic wall times, not subtractive CPU attribution.

|Rule|Words|Mean decoded|Reject in first body|Historical label seconds|Old shard seconds|
|---|---:|---:|---:|---|---:|
|T1|2097152|5.061|2097152|0.202–0.259|0.641|
|H2|2097152|4.584|2097152|0.225–0.235|0.639|
|B3|2097152|5.446|2097152|0.170–0.202|0.658|
|L1|2097152|4.272|2097152|0.145–0.183|0.562|
|B2|2097152|6.132|2097152|0.170–0.199|1.009|
|H3|2097152|5.030|2097152|0.182–0.186|0.761|

PROFILE.json gives every rejection depth, survival fraction and fraction of emitted/probed work after each depth. Body rejections are in order 4,0,1,2,3,5,6,7,8. Setup is bounded by the separately charged builds/initializations; no claim of an exact sampling-profiler decomposition is made.
