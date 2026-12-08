# Step 2312 repair receipt: id, class, journal heading, clause, cell before, cell after.
# Reads the inventory for the cell indices so that the same cell that was edited is the one
# printed.  awk only.
BEGIN{ FS="|"; OFS="\t" }
FNR==NR {
  # result_cells.tsv: id class entry clause ncols cell
  split($0,a,"\t"); k=a[1]; sub(/ ·.*/,"",k)
  C[k]=a[2]; E[k]=a[3]; Q[k]=a[4]; N[k]=a[5]
  tk[a[1]]=a[6]
  next
}
FILENAME ~ /before/ { mode="b" }
FILENAME ~ /after/  { mode="a" }
/^\| *I[0-9]+-[0-9]+ *[·|]/ {
  id=$2; gsub(/^ +| +$/,"",id); sub(/ ·.*/,"",id)
  if (!(id in C)) next
  n=split($0,f,"|"); if (f[n] ~ /^ *$/) last=n-1; else last=n
  if (last==4) cell=f[3]; else if (last==5) cell=f[5]; else if (last==7) cell=f[6]; else cell=f[last]
  gsub(/^ +| +$/,"",cell)
  if (mode=="b") B[id]=cell; else A[id]=cell
}
END{
  for (id in C) {
    if (!(id in A) || !(id in B)) continue
    if (A[id]==B[id]) continue
    print id, C[id], E[id], Q[id], B[id], A[id]
  }
}
