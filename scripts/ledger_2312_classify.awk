# Step 2312 blind-spot classification.  Joins the inventory (scripts/ledger_2312_inventory.awk)
# to a hand-reviewed decision map built below from the journal result entries.  grep/awk only.
# Every clause is copied verbatim from the named journal entry and re-verified with grep -F by
# results/gather_2312_20261208/audit.tsv before any edit is made.
BEGIN{
  FS="\t"; OFS="\t"
  E["2210"]="## Iteration 2210 result"
  E["2212"]="## Iteration 2212 result"
  E["2213"]="## Iteration 2213 result"
  E["2214"]="## Iteration 2214 result"
  E["2216"]="## Iteration 2216 result"
  E["2217"]="## Iteration 2217 result"
  E["2218"]="## Iteration 2218 result"
  E["2219"]="## Iteration 2219 result"
  E["2230"]="## Iteration 2230 result"
  E["2232"]="## Iteration 2232 result"
  E["2233"]="## Iteration 2233 result"
  E["2239"]="## Iteration 2239 result"
  E["2247"]="## Iteration 2247 result"
  E["2250"]="## Iteration 2250 result"
  E["2257"]="## Iteration 2257 result"
  E["2258"]="## Iteration 2258 result"

  C["2210"]="Accepted 9 sources, 34 facts and 6 ideas."
  C["2212"]="Accepted 43 sources, 59 facts and 6 ideas."
  C["2213"]="Accepted 36 sources, 58 facts and 3 ideas"
  C["2214"]="kept 2, 4, 5, 6 and 7; struck I2214-1"
  C["2216"]="Idea strike: I2216-1"
  C["2217"]="I2217-4 is an adjudication checklist"
  C["2218"]="All five ideas stand."
  C["2219"]="All five ideas stand."
  C["2230"]="Five ideas stand (I2230-1, -3, -4, -5, -6)"
  C["2232"]="Struck 11: I2232-1"
  C["2233"]="I2233-10 is struck"
  C["2239"]="Ideas: 14 claimed, 14 stand."
  C["2247"]="The eight that stand (-1..-8)"
  C["2257"]="The 15 that stand each carry a prediction and a cost"
  C["2258"]="I2258-1 (positional exclusion of `L L` and `D D` trigrams) and I2258-2 (the diamond-walk letter map against a frequency-matched shuffle null) each carry a prediction and a cost, and neither was run."

  # 2257: the fifteen rows in the ledger all stand (3, 4 and 8 were struck/merged and are not printed)
  for (i=1;i<=18;i++){ id="I2257-" i; if (i==3||i==4||i==8) continue; D[id]="live\t2257\t" C["2257"] }
  D["I2258-1"]="live\t2258\t" C["2258"]
  D["I2258-2"]="live\t2258\t" C["2258"]

  # 2232: five stand, eleven struck
  split("2 6 10 11 15",a," ")
  for (k in a) D["I2232-" a[k]]="live\t2232\t" C["2232"]
  split("1 3 4 5 7 8 9 12 13 14 16",b," ")
  for (k in b) D["I2232-" b[k]]="struck\t2232\t" C["2232"]

  # 2219 / 2218: all five stand
  for (i=1;i<=5;i++){ D["I2219-" i]="live\t2219\t" C["2219"]; D["I2218-" i]="live\t2218\t" C["2218"] }
  # 2217: 1,2,3,5 stand; 4 struck
  for (i=1;i<=5;i++) if (i!=4) D["I2217-" i]="live\t2217\t" C["2217"]
  D["I2217-4"]="struck\t2217\t" C["2217"]
  # 2216: 1 struck, 2 and 3 stand
  D["I2216-1"]="struck\t2216\t" C["2216"]
  D["I2216-2"]="live\t2216\t" C["2216"]
  D["I2216-3"]="live\t2216\t" C["2216"]
  # 2214: 1 and 3 struck; 2,4,5,6,7 stand; 8 and 9 unmentioned
  D["I2214-1"]="struck\t2214\t" C["2214"]
  D["I2214-3"]="struck\t2214\t" C["2214"]
  for (i=2;i<=9;i++) if (i!=3 && i!=8 && i!=9) D["I2214-" i]="live\t2214\t" C["2214"]
  D["I2214-8"]="ambiguous\t2214\t" C["2214"]
  D["I2214-9"]="ambiguous\t2214\t" C["2214"]
  # 2213: three accepted; I2213-4 has no row in the note
  for (i=1;i<=3;i++) D["I2213-" i]="live\t2213\t" C["2213"]
  D["I2213-4"]="ambiguous\t2213\t" "I2213-4 have no row in the note"
  # 2212: six accepted
  for (i=1;i<=6;i++) D["I2212-" i]="live\t2212\t" C["2212"]
  # 2210: seven rows against six accepted ideas, none named
  for (i=1;i<=7;i++) D["I2210-" i]="ambiguous\t2210\t" C["2210"]
  # 2247 correction rows: the Change cell records the review, the idea stands
  split("1 3 4 5 6",c," ")
  for (k in c) D["I2247-" c[k]]="answered\t2247\t" C["2247"]
  # the two 2247 rows that are struck are not in this table
  D["I2247-9"]="struck\t2247\t" "I2247-9 and I2247-10 are struck"
  D["I2247-10"]="struck\t2247\t" "I2247-9 and I2247-10 are struck"
  # 2239: fourteen stand
  for (i=1;i<=14;i++) D["I2239-" i]="live\t2239\t" C["2239"]
  # 2233: eleven stand, 10 struck; 13..18 have no row in the note
  for (i=1;i<=12;i++) if (i!=10) D["I2233-" i]="live\t2233\t" C["2233"]
  D["I2233-10"]="struck\t2233\t" C["2233"]
  for (i=13;i<=18;i++) D["I2233-" i]="ambiguous\t2233\t" "Eleven stand, each with a prediction and a cost"
  # 2230: five stand, 2 struck
  split("1 3 4 5 6",d," ")
  for (k in d) D["I2230-" d[k]]="live\t2230\t" C["2230"]
  D["I2230-2"]="struck\t2230\t" C["2230"]
  # the two non-step rows of the "Integrated side marathon" table
  D["I1"]="ambiguous\tnone\tnone"
  D["I2"]="ambiguous\tnone\tnone"
}
{
  if (!($4=="c6" || $3<5)) next
  key=$1
  sub(/ ·.*/,"",key)
  if (key ~ /^I[0-9]+:/) key=substr(key,1,index(key,":")-1)
  if (!(key in D)) next
  split(D[key],p,"\t")
  print $1, p[1], (p[2]=="none"?"none":E[p[2]]), p[3], $3, $5
}
