from pathlib import Path
p=Path(__file__).resolve().parent/'FOLDED_HANDOFFS_TEXT.md'
p.write_text(p.read_text().rstrip()+'\n')
