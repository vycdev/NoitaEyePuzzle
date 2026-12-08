# Step 2312 repair.  Rewrites one cell of each unambiguous blind-spot row of notes/IDEAS.md:
# the status cell of a three-cell row, the cost cell of a four-cell row (verdict appended,
# cost text kept), or the Result cell of a six-cell row.  No other cell, row, header or
# hypothesis/prediction/cost text is touched.  awk only; the verdicts and clauses are the
# ones audited in results/gather_2312_20261208/audit.tsv.
BEGIN{
  FS="|"
  S["I2214-1"]="## Iteration 2214 result\twhose nine-length residue test repeats the tested length-congruence family"
  S["I2214-3"]="## Iteration 2214 result\twhose fixed-offset indicator census repeats the tested c0 body-indicator screen"
  S["I2216-1"]="## Iteration 2216 result\tapplies I2213-4's own dating method"
  S["I2217-4"]="## Iteration 2217 result\tan adjudication checklist that the note itself says supplies no cipher evidence"
  S["I2230-2"]="## Iteration 2230 result\tis struck as already covered"
  S["I2232-1"]="## Iteration 2232 result\ta branch-name census whose own prediction"
  S["I2232-3"]="## Iteration 2232 result\tnear-duplicate of the provenance census"
  S["I2232-4"]="## Iteration 2232 result\treading plans, some already executed in this step's own continuations"
  S["I2232-5"]="## Iteration 2232 result\treading plans, some already executed in this step's own continuations"
  S["I2232-7"]="## Iteration 2232 result\toverlaps the mod-gate chronology"
  S["I2232-8"]="## Iteration 2232 result\treading plans, some already executed in this step's own continuations"
  S["I2232-9"]="## Iteration 2232 result\tpatch-line audit"
  S["I2232-12"]="## Iteration 2232 result\tprovenance bookkeeping"
  S["I2232-13"]="## Iteration 2232 result\treading plans, some already executed in this step's own continuations"
  S["I2232-14"]="## Iteration 2232 result\tsilence baseline, a record statistic rather than a statement about the eyes"
  S["I2232-16"]="## Iteration 2232 result\treading plans, some already executed in this step's own continuations"
  S["I2233-10"]="## Iteration 2233 result\tIts prediction is arithmetic on recorded tables"

  L["I2230-1"]="## Iteration 2230 result\tFive ideas stand (I2230-1, -3, -4, -5, -6)"
  L["I2230-3"]="## Iteration 2230 result\tFive ideas stand (I2230-1, -3, -4, -5, -6)"
  L["I2230-4"]="## Iteration 2230 result\tFive ideas stand (I2230-1, -3, -4, -5, -6)"
  L["I2230-5"]="## Iteration 2230 result\tFive ideas stand (I2230-1, -3, -4, -5, -6)"
  L["I2230-6"]="## Iteration 2230 result\tFive ideas stand (I2230-1, -3, -4, -5, -6)"
  for (i=1;i<=12;i++) if (i!=10) L["I2233-" i]="## Iteration 2233 result\tEleven stand, each with a prediction and a cost"
  for (i=1;i<=14;i++) L["I2239-" i]="## Iteration 2239 result\tIdeas: 14 claimed, 14 stand."
}
{
  if ($0 ~ /^\| *I[0-9]+-[0-9]+ *[·|]/) {
    id=$2; gsub(/^ +| +$/,"",id); sub(/ ·.*/,"",id)
  } else { print; next }
  n=split($0,f,"|")
  # n = cells + 2 (empty leading and, usually, trailing field)
  if (id in S) {
    split(S[id],p,"\t")
    if (f[n] ~ /^ *$/) { last=n-1 } else { last=n }
    if (last==4) {                      # three-cell row: status cell is f[3]
      f[3]=" **Struck** (`" p[1] "`): " p[2] "; " substr(f[3],2)
    } else if (last==5) {               # four-cell row: verdict appended to the cost cell
      f[5]=f[5] " — **Struck** (`" p[1] "`): " p[2] "."
    } else if (last==7) {               # six-cell row: Result cell is f[6]
      t=f[6]; sub(/ +$/,"",t)
      f[6]=" **Struck** (`" p[1] "`): " p[2] "; " substr(t,2)
    }
    s=f[1]; for(i=2;i<=n;i++) s=s"|"f[i]; print s; next
  }
  if (id in L) {
    split(L[id],p,"\t")
    if (f[n] ~ /^ *$/) { last=n-1 } else { last=n }
    if (last==7) {
      t=f[6]; sub(/ +$/,"",t)
      f[6]=" unrun; " substr(t,2) "; **Live** (`" p[1] "`): " p[2]
      s=f[1]; for(i=2;i<=n;i++) s=s"|"f[i]; print s; next
    }
  }
  print
}
