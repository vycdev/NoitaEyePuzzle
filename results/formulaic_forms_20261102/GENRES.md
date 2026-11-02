# Step 911 frozen menu — before any statistic

Frozen 2026-11-02, before control or source card computation. The eight genres
below form nine language cells. Public documents are deliberately formula rich;
this is an authored menu, not a random sample of all writing. No card is used to
choose documents, records, offsets, padding, or null suffixes.

|Genre|Language|Calibration whole documents|Fresh confirmation whole documents|Record splitter|
|---|---|---|---|---|
|ship_logs|en|Cook first-voyage journal, Gutenberg 8106|Cook second-voyage narrative, Gutenberg 15777|Daily entries beginning with weekday/date; retain undated paragraphs within their entry. If a document has fewer than nine detected date entries, use its original blank-line paragraphs and disclose the fallback.|
|expedition|en|Scott's Last Expedition volume I, Gutenberg 11579|Shackleton, South!, Gutenberg 5199|Original blank-line paragraphs, including dated diary paragraphs; no artificial sentence or fixed-width splitting.|
|diaries|en|Pepys complete Diary, Gutenberg 4200|Evelyn Diary volume I, Gutenberg 41218|Original blank-line paragraphs, including dated entries.|
|litanies|en|Manual of Prayers for the Catholic Laity: Litany of the Blessed Virgin (complete prayer)|Gahan Complete Manual of Catholic Piety, Gutenberg 62988: Litany of the Saints (complete prayer)|Each printed invocation/response line; final prose prayer is a paragraph. Wikisource page text only, excluding navigation.|
|cumulative_tales|en|Jacobs English Fairy Tales, Gutenberg 7439: The Old Woman and Her Pig; Titty Mouse and Tatty Mouse; Henny-Penny; The Cat and the Mouse|Jacobs More English Fairy Tales, Gutenberg 14241: The Old Woman and her Pig, if present; The Wee Bannock; The Cat and the Mouse, if present; otherwise all tales whose title contains Cat, Mouse, Bannock, or Johnny|Whole named tale is the document unit; original paragraphs and deliberate verse lines are records. Never concatenate across tale boundaries. No other tales added for capacity.|
|refrain_ballads|en|A Book of Old English Ballads, Gutenberg 9405|Ballads of Scottish Tradition and Romance, Gutenberg 20624|Printed nonempty verse lines; remove title/front matter and editorial notes when distinguishable by section headings.|
|runic_epic|fi|Kalevala 1849, local Gutenberg 7000|Vanha Kalevala 1835, Gutenberg 48380|Printed nonempty verse lines, excluding prose introduction, contents, runo headings and summaries. Whole editions are the split units. They share source traditions and are not independent authors.|
|runic_epic|en|Crawford Kalevala, local Gutenberg 5186|Kirby Kalevala volume I, Gutenberg 25953, and volume II, Gutenberg 33089|Printed verse lines, excluding introductions, contents, headings, summaries and notes. Translation confirms English only, not Finnish.|
|runic_songs|fi|Kanteletar, Gutenberg 7078|Leino Helkavirsiä I–II, Gutenberg 13129|Printed nonempty verse lines, excluding introductions, contents, poem headings and notes. This deliberately heterogeneous cell compares collected folk songs with authored runic imitation; transfer is conditional on that menu.|

The complete source bytes, retrieval URLs, SHA256, sizes, and deterministic
extraction coordinates go in BOOKS.json before screening. HTML text extraction
uses BeautifulSoup's main content and removes navigation, scripts and styles.
Only the public full text is used. Missing title/section adapters are repaired
from visible source structure before screening, with the repair logged. Missing
public files get at most three public download attempts, then a precise capacity
or external-blocker receipt; no private substitute.

Normalization is byte-identical source901.normalize (902/907 rules): NFC,
uppercase, keep English A–Z plus space, Finnish A–Z/ÅÄÖ plus space; every other
character becomes a space, collapse spaces, trim. No transliteration, invented
words, imposed opening tree, or imposed refrain. Structural labels are metadata.

Construction is 907's rule: nine consecutive records in document order start the
nine body slots of lengths 98/102/117/101/136/123/118/119/113. A short record is
padded by subsequent records in the same document, separated by one space; clip
at its slot length. Never wrap a document or cross its end. Bodies within a set
can consequently overlap. After each complete set, advance beyond BOTH its
nine start records and its last padding record. Thus consecutive sets share no
record or source character. Use all such calibration sets in document order,
capped at the first 600 per genre/language cell. No alternative arrangement
rule is used (one rule; selection cost log2(1)=0 bits).

MAPW and frontier-free M/R are evaluated on plaintext first. Screen-powered:
at least 300 non-overlapping text sets. Report two-sided 95% Wilson intervals
and a text-set clustered bootstrap envelope; zero-cell upper bounds retain
the Wilson upper limit (the zero bootstrap is not treated as certainty).
Report maximal shifted cross-body repeat lengths, especially 25–34, and natural
opening equalities; those are report-only. Longest repeat is zero if no shifted
cross-body match exists. M counts only maximal runs at least 24, as frozen907.

Only cells with calibration plaintext MAPW >=1% enter encryption: first 64
screen sets, four fresh keys each, I_ARC graded and K_N1 report-only, with907's
same-document word-aligned opening-preserving matched null. If a cell has fewer
than 64 available sets, use every set and disclose its finite capacity. At most
two GENRES confirm: rank by pooled I_ARC pilot joint share, then pooled
plaintext MAPW, then genre name lexically. Keep language strata beside pooling.
Power, floor, text-set clustering and paired test are frozen907. Required fresh
size is computed before accessing confirmation cards. A confirmation document
confirms its own language only. An insufficient fixed-document capacity is
UNPOWERED, never repaired by overlapping samples or repeated keys.

Final precedence: FAILED_CONTROL, BUILD_BLOCKED, FORMULAIC_CARRIES,
FORMULAIC_MAP_ONLY, FORMULAIC_WEAK, FORMULAIC_NONE, UNPOWERED; INCOMPLETE only for
an actual unfinished required stage. CARRIES: a fresh genre/language joint at
floor, clustered lower95 above half-floor, paired null p<.01. MAP_ONLY: some
fresh/pilot MAPW >=4%, no joint at floor. WEAK: MAPW in [1%,4%), nothing higher.
NONE: controls pass, at least six distinct genres including two Finnish genres
are screen-powered, every powered cell plaintext MAPW upper95 <1%. Other
complete outcomes are UNPOWERED. Labels are graded on their named statistic,
not on packet first-failure clauses. All failures still get reported.

Recount: independent Python union-find map/lag loops on at least16 sets per
screened cell (all if fewer), plus every pass of MAPW or frontier-free M/R;
every encrypted MAPW/LATE5/joint pass is recounted. Rebuild every table and final
label from saved rows. Controls include1024 fresh Newton RW_HEADER packets,
plaintext/encrypted MAPW equality, shifted-formula M positive and word-aligned
null negative, and three faults reaching FAILED_CONTROL via final_label.

Eye lengths/cards are Eye-exposed; the menu is ours. A positive does not recover
Eye plaintext or identify its source/cipher. No planner weights are applied.
