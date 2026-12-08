# Step 2310 ledger status inventory.  Prints one line per idea-row of notes/IDEAS.md:
# section index, section heading, id, status cell, kind, and whether the id is named
# in the section's own prose.  grep/awk only; no arithmetic at any published count.
#
# Tables are identified by their header line so that the status column is taken from
# the right place in both ledger schemas:
#   | ID | Hypothesis | Prediction | Rough cost | Status |          (5 columns)
#   | Idea | Hypothesis | Expected observation | Test | Result | Numbers |  (6 columns)
# Tables whose header is neither (e.g. "| Row | Now stated as | Change |") are not
# idea tables and their rows are flagged "nocell".
BEGIN{ FS="|"; sec=0; kind="none" }
/^## / || /^### / {
  sec++; cur=$0; sub(/^#+ /,"",cur); shead[sec]=cur; kind="none"; next
}
/^# / && !/^## / {
  sec++; cur=$0; sub(/^#+ /,"",cur); shead[sec]=cur; kind="none"; next
}
/^\| *---/ { next }
/^\| *ID *\|/     { kind="c5"; next }
/^\| *Idea *\|/   { kind=($0 ~ /\| *Numbers *\|/) ? "c6" : "c5"; next }
/^\| *Row *\|/    { kind="other"; next }
/^\| *I[0-9]/ {
  id=$2; gsub(/^ +| +$/,"",id)
  n=split($0,f,"|"); last=n; if (f[n] ~ /^ *$/) last=n-1
  if (kind=="c6") { status=f[6]; cells=6 }
  else            { status=f[last]; cells=last-1 }
  gsub(/^ +| +$/,"",status)
  if (kind=="other" || cells<5) kind2="nocell"; else kind2="cell"
  rows[++nr]=id SUBSEP sec SUBSEP status SUBSEP kind2 SUBSEP NR
  next
}
!/^\|/ && !/^<!--/ && !/^-->/ && !/^$/ { prose[sec]=prose[sec] " " $0 }
END{
  for (i=1;i<=nr;i++){
    split(rows[i],a,SUBSEP)
    id=a[1]; s=a[2]; st=a[3]; k=a[4]
    p=prose[s]; hit=index(p,id); clause="-"
    if (hit>0){ b=hit-140; if (b<1) b=1; clause=substr(p,b,300); gsub(/[ \t]+/," ",clause) }
    printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\n", s, shead[s], id, st, k, (hit>0?"named":"silent"), clause
  }
}
