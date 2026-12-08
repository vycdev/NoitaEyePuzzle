# Step 2312 blind-spot inventory.  Prints one line per idea row of notes/IDEAS.md with
# the nearest "#" and "##" headings and the row verbatim, so that four-cell tables,
# six-column Result cells and mis-headed pastes are all reachable.  grep/awk only.
#
# Output columns:
#   id  lineno  ncols  kind  cell  last_h  last_h2  now_h  now_h2  row
# kind is c4 / c5 / c6 / other; cell is the status or Result cell.
# Tables are identified by their header line (as in scripts/ledger_2310_inventory.awk).
function steptok(s,   t) {
  # first "step NNNN" (any case, space or hyphen), else "step NNN"
  if (match(s, /[Ss]tep[s]?[- ][0-9][0-9][0-9][0-9]/)) {
    t=substr(s, RSTART, RLENGTH); gsub(/[^0-9]/,"",t); return t
  }
  if (match(s, /[Ss]tep[s]?[- ][0-9][0-9][0-9]/)) {
    t=substr(s, RSTART, RLENGTH); gsub(/[^0-9]/,"",t); return t
  }
  return "none"
}
BEGIN{ FS="|"; h="#none"; h2="##none"; hstep="none"; h2step="none" }
/^# / && !/^## / {
  h=$0; sub(/^#+ +/,"",h); h2="#none"; h2step="none"
  hstep=steptok(h)
  next
}
/^## / || /^### / {
  h2=$0; sub(/^#+ +/,"",h2)
  h2step=steptok(h2)
  next
}
/^\| *---/ { next }
/^\| *ID *\|/     { kind="c5"; next }
/^\| *Idea *\|/ {
  n=split($0,f,"|"); last=n; if (f[n] ~ /^ *$/) last=n-1
  if ($0 ~ /\| *Numbers *\|/) kind="c6"
  else if (last==5) kind="c4"
  else kind="c5"
  next
}
/^\| *Row *\|/    { kind="other"; next }
/^\| *I[0-9]/ {
  id=$2; gsub(/^ +| +$/,"",id)
  n=split($0,f,"|"); last=n; if (f[n] ~ /^ *$/) last=n-1
  nc=last-1
  # c6 tables are | Idea | Hypothesis | Expected | Test | Result | Numbers |, so the Result
  # cell is the one before the last; every other table's status (when it has one) is last.
  if (kind=="c6") cell=f[last-1]
  else cell=f[last]
  gsub(/^ +| +$/,"",cell)
  gsub(/\t/," ",cell)
  row=$0; gsub(/\t/," ",row)
  k=kind
  printf "%s\t%d\t%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n", id, NR, nc, k, cell, h, h2, hstep, h2step, row
  next
}
