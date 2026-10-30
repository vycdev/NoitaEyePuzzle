"""Post-seal prose clarification; frozen scientific and delivery drafts preserved."""
from common701 import *
import deliver701

def main():
 deliver701.main()
 p=ROOT/'notes/CONTENT_CLOCKED_BATCH_20261030.md';text=p.read_text()
 addition=(G/'report_clarification/ADDED_PARAGRAPH.txt').read_text().strip()
 marker='\n[MAIN_TABLES]'
 assert text.count(marker)==1;text=text.replace(marker,'\n'+addition+'\n'+marker)
 marker='\nThe real finalizer and Markdown renderer'
 disclosure='\nThe third formatting-only allowance records a report-generator prose edit caught by the numerical seal. The exact sealed generator was restored byte-for-byte; this prose clarification is applied separately. No scientific code, row or numerical value changed. [FORMATTING_REPAIR_3](../results/content_clocked_batch_20261030/FORMATTING_REPAIR_3.json).\n'
 assert text.count(marker)==1;text=text.replace(marker,disclosure+marker);p.write_text(text)
 checkseal('PRE_PILOT_SEAL.json');checkseal('MAIN_FREEZE.json');checkseal('NUMERICAL_SEAL.json')
 # Render the complete final report with the same renderer as the controls.
 renderer=load(D/'FINALIZER_CONTROLS.json')['renderer']
 if renderer=='markdown_it':
  from markdown_it import MarkdownIt
  html=MarkdownIt('commonmark').enable('table').render(text)
 else:
  import markdown2
  html=markdown2.markdown(text,extras=['tables'])
 assert '<table>' in html and 'SOURCE_LIMITED' in html
 (G/'FINAL_REPORT.html').write_text(html)
 save('REPORT_RENDER.json',dict(status='PASS',renderer=renderer,report=pin(p),html=pin(G/'FINAL_REPORT.html'),scientific_seals_unchanged=True,formatting_repairs=3,logic_repairs=1))

if __name__=='__main__':main()
