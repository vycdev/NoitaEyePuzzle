# Fixed 305 paired low-S2 anatomy: numerical report

Descriptive conditioning on observed LF4 S2; shared source/key factory, discovery and graph evaluator. No independent replication or causal inference.

|LF4 S2 stratum|n EN/FI|K0/LF4 returns|loss/gain/both/neither|gap|equal/different signed contributions (share %)|reader-bank availability mean / density|same-site availability mean|joint K0/LF4|
|---|---|---|---|---|---|---|---|---|
|pooled|64 32/32|5915/3212|5258/2555/657/65258|2703|equal 3013 (111.468738%), different -310 (-11.468738%)|17.055352 / 0.020896|3.890869|32/13|
|0–44|26 16/10|2125/834|1983/692/142/27135|1291|equal 1357 (105.112316%), different -66 (-5.112316%)|16.577190 / 0.020876|3.583634|12/4|
|45–66|26 11/15|2494/1428|2200/1134/294/26324|1066|equal 1247 (116.979362%), different -181 (-16.979362%)|17.259816 / 0.020776|3.942174|14/6|
|67–95|11 4/7|1164/850|961/647/203/10861|314|equal 363 (115.605096%), different -49 (-15.605096%)|18.094460 / 0.021537|4.425268|6/3|
|>=96|1 1/0|132/100|114/82/18/938|32|equal 46 (143.750000%), different -14 (-43.750000%)|12.741319 / 0.017478|4.666667|0/0|

Floor order: passages, extras, max offsets, closures, noncommuting, triangle agreements.

pooled: floor intersection {"K0_joint_LF4_only_triangle_fails": 19, "K0_joint_LF4_triangle_fails": 23, "K0_only_joint": 23, "LF4_only_joint": 4, "both_joint": 9, "neither_joint": 28}.
K0: floors [60, 63, 63, 59, 63, 33]; S2 median 87.000000; E8 median/mean 0.421766/0.427480, missing 0; triangle maximum overlap median 32.000000, distinct median 25.000000; guards bank/selected 0/0.
LF4: floors [46, 50, 49, 47, 47, 13]; S2 median 49.500000; E8 median/mean 0.216061/0.249101, missing 0; triangle maximum overlap median 29.000000, distinct median 23.000000; guards bank/selected 98203/3460.
pooled, lags 1–8: {"opportunities": 18432, "partition": {"K0_only": 2318, "LF4_only": 582, "both": 228, "neither": 15304}, "signed_relation": {"different": -137, "equal": 1873}}.
pooled, lags 9–32: {"opportunities": 55296, "partition": {"K0_only": 2940, "LF4_only": 1973, "both": 429, "neither": 49954}, "signed_relation": {"different": -173, "equal": 1140}}.
0–44: floor intersection {"K0_joint_LF4_only_triangle_fails": 9, "K0_joint_LF4_triangle_fails": 10, "K0_only_joint": 10, "LF4_only_joint": 2, "both_joint": 2, "neither_joint": 12}.
K0: floors [25, 26, 25, 24, 26, 12]; S2 median 73.500000; E8 median/mean 0.426986/0.433221, missing 0; triangle maximum overlap median 32.000000, distinct median 24.000000; guards bank/selected 0/0.
LF4: floors [18, 18, 18, 18, 17, 4]; S2 median 33.500000; E8 median/mean 0.230147/0.256051, missing 0; triangle maximum overlap median 29.000000, distinct median 22.000000; guards bank/selected 39093/1557.
0–44, lags 1–8: {"opportunities": 7488, "partition": {"K0_only": 897, "LF4_only": 175, "both": 49, "neither": 6367}, "signed_relation": {"different": -10, "equal": 732}}.
0–44, lags 9–32: {"opportunities": 22464, "partition": {"K0_only": 1086, "LF4_only": 517, "both": 93, "neither": 20768}, "signed_relation": {"different": -56, "equal": 625}}.
45–66: floor intersection {"K0_joint_LF4_only_triangle_fails": 7, "K0_joint_LF4_triangle_fails": 10, "K0_only_joint": 10, "LF4_only_joint": 2, "both_joint": 4, "neither_joint": 10}.
K0: floors [24, 25, 26, 24, 25, 15]; S2 median 90.500000; E8 median/mean 0.417648/0.428501, missing 0; triangle maximum overlap median 32.000000, distinct median 25.500000; guards bank/selected 0/0.
LF4: floors [19, 23, 21, 20, 21, 6]; S2 median 55.500000; E8 median/mean 0.178628/0.235426, missing 0; triangle maximum overlap median 29.000000, distinct median 23.000000; guards bank/selected 40708/1321.
45–66, lags 1–8: {"opportunities": 7488, "partition": {"K0_only": 959, "LF4_only": 224, "both": 110, "neither": 6195}, "signed_relation": {"different": -100, "equal": 835}}.
45–66, lags 9–32: {"opportunities": 22464, "partition": {"K0_only": 1241, "LF4_only": 910, "both": 184, "neither": 20129}, "signed_relation": {"different": -81, "equal": 412}}.
67–95: floor intersection {"K0_joint_LF4_only_triangle_fails": 3, "K0_joint_LF4_triangle_fails": 3, "K0_only_joint": 3, "LF4_only_joint": 0, "both_joint": 3, "neither_joint": 5}.
K0: floors [10, 11, 11, 10, 11, 6]; S2 median 110; E8 median/mean 0.400000/0.410411, missing 0; triangle maximum overlap median 31, distinct median 25; guards bank/selected 0/0.
LF4: floors [9, 9, 10, 9, 9, 3]; S2 median 76; E8 median/mean 0.252632/0.274912, missing 0; triangle maximum overlap median 29, distinct median 23; guards bank/selected 17065/571.
67–95, lags 1–8: {"opportunities": 3168, "partition": {"K0_only": 407, "LF4_only": 172, "both": 66, "neither": 2523}, "signed_relation": {"different": -26, "equal": 261}}.
67–95, lags 9–32: {"opportunities": 9504, "partition": {"K0_only": 554, "LF4_only": 475, "both": 137, "neither": 8338}, "signed_relation": {"different": -23, "equal": 102}}.
>=96: floor intersection {"K0_joint_LF4_only_triangle_fails": 0, "K0_joint_LF4_triangle_fails": 0, "K0_only_joint": 0, "LF4_only_joint": 0, "both_joint": 0, "neither_joint": 1}.
K0: floors [1, 1, 1, 1, 1, 0]; S2 median 132; E8 median/mean 0.439394/0.439394, missing 0; triangle maximum overlap median 30, distinct median 24; guards bank/selected 0/0.
LF4: floors [0, 0, 0, 0, 0, 0]; S2 median 100; E8 median/mean 0.140000/0.140000, missing 0; triangle maximum overlap median 0, distinct median 0; guards bank/selected 1337/11.
>=96, lags 1–8: {"opportunities": 288, "partition": {"K0_only": 55, "LF4_only": 11, "both": 3, "neither": 219}, "signed_relation": {"different": -1, "equal": 45}}.
>=96, lags 9–32: {"opportunities": 864, "partition": {"K0_only": 59, "LF4_only": 71, "both": 15, "neither": 719}, "signed_relation": {"different": -13, "equal": 1}}.
