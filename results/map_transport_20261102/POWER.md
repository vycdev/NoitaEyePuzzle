# Pre-main power check

{
  "status": "POWERED",
  "interval": "two-sided Clopper-Pearson95%",
  "conditional_independent_packet_power": true,
  "target_probability": 0.9,
  "designs": {
    "512": {
      "n": 512,
      "half_floor_expected_count": 5,
      "half_floor_expected95": [
        0.0031782607998062633,
        0.02264162068722705
      ],
      "rate_2_6pct_expected_count": 13,
      "rate_2_6pct_expected95": [
        0.013587156828088611,
        0.04302739655157609
      ],
      "upper_below_2pct_count_at_most": 4,
      "lower_above_1pct_count_at_least": 11,
      "prob_upper_below_2pct_at_true_1pct": 0.4187321308872768,
      "prob_lower_above_1pct_at_true_2_6pct": 0.777618222547902
    },
    "1024": {
      "n": 1024,
      "half_floor_expected_count": 10,
      "half_floor_expected95": [
        0.00469264894749436,
        0.017885790560227502
      ],
      "rate_2_6pct_expected_count": 27,
      "rate_2_6pct_expected95": [
        0.017446446252622004,
        0.03813225391319969
      ],
      "upper_below_2pct_count_at_most": 11,
      "lower_above_1pct_count_at_least": 18,
      "prob_upper_below_2pct_at_true_1pct": 0.6696238593132249,
      "prob_lower_above_1pct_at_true_2_6pct": 0.9696481975818695
    },
    "2048": {
      "n": 2048,
      "half_floor_expected_count": 20,
      "half_floor_expected95": [
        0.005975012646245219,
        0.015042101721293211
      ],
      "rate_2_6pct_expected_count": 53,
      "rate_2_6pct_expected95": [
        0.019443798508920078,
        0.03371484457996392
      ],
      "upper_below_2pct_count_at_most": 28,
      "lower_above_1pct_count_at_least": 31,
      "prob_upper_below_2pct_at_true_1pct": 0.9569112841988685,
      "prob_lower_above_1pct_at_true_2_6pct": 0.9996699666624169
    }
  },
  "planned_n": {
    "a": 2048,
    "b": 4096,
    "c_C1": 1024,
    "c_G3L": 1024,
    "d_topology": 512,
    "d_generic": 512
  },
  "graded_b_English_n": 2048,
  "projected_main_numerical_seconds": 1485.1513733277097,
  "numerical_room_after_300s_recount_reserve": 2906.247724165907,
  "selection": "sample size only; no cell or source-law selection based on pilot outcome",
  "Morris_floor": 0.022390365600585938
}

The main uses fresh disjoint namespaces. b is enlarged to retain adequate English-only n; Finnish stays report-only. Both expected-count inequalities and >=90% exact decision probability must hold for a and English b. No book-population inference is claimed. The historical Morris floor is held fixed at559/4096 * .5 *168/512 = 0.022390365600585938. The2.0% threshold and both source-/cipher-derived dynamic903 floors are reported separately.
