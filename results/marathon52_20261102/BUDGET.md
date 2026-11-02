# Depth budget, frozen-table arithmetic

Units are pair-position coincidences in the 36 body pairs at fork+lag, counting a slot once when its backward aligned plaintext equality depth is >=4. Bins are 1–4, 5–8, 9–16, 17–32, 33–64. These are not distinct letters, words, runs or independent packet observations. Eye comparators supplied in the task: S2=66 and raw bins [4,11,17,34,17].

For each bin, pool depths0–3 and depths4–5+ separately using only 885’s frozen numerator/denominator table. Choose the smallest integer deep-slot count whose exact convolution median reaches the target. The deep4/5+ mixture is fixed by that table, not fitted here. Remaining slots receive its shallow rate. No data or rate is fitted to the eyes.

The 20,000 simulations give a central80% conditional Bernoulli packet band. The table cannot identify within-packet dependence: this is a model-based packet band, not an empirical or calibrated predictive interval. Rates and required budgets are conditional on 885’s REAL/SUM_F source and key laws. A source with a different depth4/5+ mix or state history can differ.

|Machine|deep slots required per bin|conditional bin80% bands|S2 deep slots / simulated80% band|REAL mean deep slots|
|---|---|---|---|---|
|I_ARC|[0, 11, 18, 62, 1]|[[2.0, 7.0], [8.0, 14.0], [13.0, 21.0], [27.0, 40.0], [12.0, 22.0]]|91 / [57.0, 66.0, 75.0]|[2.85, 15.7, 26.78, 53.99, 1.63]|
|K_N1|[0, 11, 16, 46, 0]|[[2.0, 7.0], [8.0, 14.0], [13.0, 21.0], [28.0, 40.0], [13.0, 24.0]]|73 / [58.0, 66.0, 75.0]|[2.85, 15.7, 26.78, 53.99, 1.63]|

|885 law|mean deep slots per bin|I_ARC S2 forecast|K_N1 S2 forecast|
|---|---|---:|---:|
|TA_C1_SCATTER_W32_q5|[1.98, 8.81, 21.68, 14.83, 2.09]|48.07|52.26|
|TA_C1_TEMPLATE_W32_q5|[0.3, 3.02, 14.66, 8.45, 1.03]|36.72|39.59|
|TA_G3L_SCATTER_W32_q5|[1.84, 9.09, 21.36, 16.1, 2.24]|46.74|50.80|
|TA_G3L_TEMPLATE_W32_q5|[0.27, 2.8, 15.52, 10.05, 1.04]|37.25|40.30|

The first four required bin medians sum to66; their jointly simulated S2 median can differ by rounding. No claim that every source needs exactly these counts: the conditional table is an accounting forecast. In particular, its shallow baseline can already exceed a late-bin target. All choices here use exposed Eye summary facts.
