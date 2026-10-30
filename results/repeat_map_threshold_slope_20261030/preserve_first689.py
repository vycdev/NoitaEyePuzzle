"""Preserve first-pass output before the second, post-supplement census."""
import pathlib,shutil
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';dest=G/'first_pass';dest.mkdir(exist_ok=False)
for x in ('compact_rows.jsonl','audit_progress.jsonl','final_report'):shutil.move(str(G/x),str(dest/x))
shutil.move(str(G/'factory/validation_replay'),str(dest/'validation_replay'))
for x in ('CENSUS_SEAL.json','ARCHIVE_COMPARISON.json','VALIDATION.json','SUMMARY.json','TABLES.md'):shutil.move(str(D/x),str(dest/x))
