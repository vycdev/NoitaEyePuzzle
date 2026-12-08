# Step 2310 status classification.  Reads the inventory from
# scripts/ledger_2310_inventory.awk plus the hand-reviewed paragraph-verdict
# map (section_verdicts.tsv) and prints one row per idea row with the verdict
# class and the deciding clause.  grep/awk only.
#
# Classes: live | struck | merged | answered | ambiguous | no-status-cell
BEGIN{ FS="\t"
  while ((getline line < MAP) > 0) {
    split(line,f,"\t"); V[f[1]]=f[2]; W[f[1]]=f[3]
  }
}
{
  id=$3; st=$4; kind=$5; cls=""; why=""
  if (kind=="nocell")          { cls="no-status-cell"; why="four-cell table, no status column" }
  else if (id in V)            { cls=V[id]; why=W[id] }
  else if (st ~ /^[Uu]nrun/)   { cls="live"; why="cell unrun; own section strikes or merges no row of this table" }
  else if (st ~ /[Ss]truck/)   { cls="struck";  why="cell: " st }
  else if (st ~ /[Mm]erged/)   { cls="merged";  why="cell: " st }
  else                         { cls="answered"; why="old-schema Result cell: " st }
  printf "%s\t%s\t%s\t%s\t%s\t%s\n", id, $1, $2, st, cls, why
}
