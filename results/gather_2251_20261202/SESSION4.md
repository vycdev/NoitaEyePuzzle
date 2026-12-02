# Step 2251, session 4 — routes, statuses and quoted strings

Gathering only. No test, no fit, no count of glyphs, no Eye input read. All times UTC from
`date -u`, 2026-12-02. Fetched artefacts live in the ignored `generated/gather2251/`; the
SHA-256 lines below are over the bytes as served, from `shasum -a 256`.

## What the session read first

`notes/gather/GATHER_2251.md` (699 lines, whole), `results/gather_2251_20261202/CLOCK.md`,
`RESEARCH_STATE.md` (lane 3's not-yet-visited line), `git log -3`. Nothing already listed in the
note was re-read beyond the four checks in the "already covered" list, which were opened only to
establish that they were already held.

## Routes and statuses

| Route | Status | Bytes | Note |
| --- | --- | --- | --- |
| `api.github.com/search/repositories?q=noita+eye&per_page=30` | 200 | 186,064 | 51 repositories total; 30 listed |
| `steamcommunity.com/app/881100/discussions/search/?q=eyes` | 200 | 67,477 | 10 hits |
| `...&q=cipher` | 200 | 67,335 | 10 hits |
| `...&q=glyphs` | 200 | 63,611 | 10 hits |
| `...&q=eye+messages` | 200 | 67,477 | 10 hits |
| `steamcommunity.com/app/881100/guides/?searchText=eye` | 200 | 111,010 | 22 titles |
| `...&searchText=cipher` | 200 | 62,574 | 1 title |
| `steamcommunity.com/app/881100/discussions/0/595145745197212875/` | 200 | 50,742 | the new thread |
| `.../0/3415432674407252027/` | 200 | 72,507 | already GATHER_2207 |
| `.../0/523083613234794737/` | 200 | 70,482 | "New cipher?" — Morse, out of scope |
| `noita.fandom.com/ru/api.php?action=parse&page=Eye_Messages&prop=wikitext` | 200 | 13,583 | 7,892 chars of wikitext |
| `api.github.com/repos/Neontree0720/lumencrypt-research/commits?per_page=1` | 200 | — | HEAD `8a86674`, 2026-12-02T09:21:19Z |

Artefact hashes (as served):

```
80efc1972f6b43e7e59c9f74c481cde7fa8cd43cbc1c00cfa92d3b2dadfe4238  gh_repos.json
9706112814caa4943ffc1bb6b3b6be171ef2546fd2b1fa48319336618131ac2b  steam_cipher.html
abc762b9732929d56faa346d705d41eb959066ea16b6c924d2bbfe4f995c0497  steam_glyphs.html
c796b5f99fa89694dc43908927b940ece5ca6d07b56c71feb54d006cdd27fd69  steam_eye_messages.html
ca25ae60695544a0cfb42345c5e475a0e163432165b12b2dd579f00a95057e18  guides_eye.html
7b40d45b5f0ad7dabb6dd1b5ad52d6e377013bf17888a5fa6ddb8e3dddeb89fe  guides_cipher.html
50cbc422391d02de40c9576d01d06208dd411f021fb80f10ba17290093b96764  st_595145745197212875.html
7c8100fdd052a5ace8d250893935c60ed900e5bf6b3ef043b614d0a380eb8a5f  ru_eye.json
```

## Quoted strings (verbatim as served)

**S2251-19, thread `595145745197212875`, "Did anyone ever solve the eye puzzle or the cauldron
room?", posted 2025-04-08 14:49, one reply 15:45:**

> I haven't kept up with Noita news for a bit. Did the community ever figure out the meaning of
> the eye glyphs, and did anyone ever solve what the purpose of the cauldron room was?
>
> The Cauldron was speculated to help with a cipher that gave a useless message. I believe it was
> also used to help out solve the Cessation quest. Eyes? Nope. Nothing but red strings on a cork
> board.

**Thread `523083613234794737`, "New cipher?", 2025-02-16** (out of scope, recorded so it is not
opened again as an eye lead):

> Recently, as usual, I tried to break the run and accidentally destroyed the place with the
> essence of the earth, and there was a Morse code there. Is this a new code? […] Я недавно играл
> в ноиту, за эсенцией земли( ее многогранником) Шифр морзе

**Russian Fandom eye page, `api.php` wikitext, 7,892 characters, revision 2026-07-18** — first
three sentences, which are the "one of two" opening and the method rule:

> Добро пожаловать, искатель истинных знаний, в архивы «Посланий Ока». Эти послания — один из двух
> секретов в игре, которые можно увидеть, только играя без включенных модов. Второй секрет —
> Комната с котлом. […] Ни один из опубликованных переводов «глазков» не является удачным, и не
> стоит верить тем, кто утверждает, что разгадал их смысл, не представив метода.

That is the 2023-05-20 Fandom text: its section set is F2220-22, its worked hex example
(`acf686745634505c` → base-7 → minus one → `[2, 0, 1, 0, 1, 3, 2, 2, 3, 3, 0, 4, 0, 4, 1, 1, 3, 0,
2, 3, 2, 1]`) is F2219-29, and the method sentence is F2245-54.

## Steam hit inventory

Eye-relevant threads returned by the four discussions searches, with the credit each already has:

| Thread id | Title | Date | Credit |
| --- | --- | --- | --- |
| `4700161534027181070` | Eye Messages discovery(?) | 2024-10-22 | S2162-11 |
| `3826412582667042696` | Three-Eye Secret Writing | 2023-04-12 | S2162-12 |
| `4855155152090234980` | i solved the eyes | 2024-09-20 | S2245-66 |
| `3415432674407252027` | have all the secrets been discovered? | 2022-06-28 | GATHER_2207 line 88 |
| `595145745197212875` | Did anyone ever solve the eye puzzle or the cauldron room? | 2025-04-08 | **S2251-19, new** |

Non-eye hits returned by the same queries and dismissed: "eye guys", "blurry vision", "If you are
frustrated with the game…", "How to have fun in this game", "bridge boss without cheese?", "is
using the game's wiki intended…", "Where are the bosses?", "secret?" (a link to guide
2095726259), "DEVS: Do you have a roapmap?", "i dug into the mountain…", "New cipher?" (Morse),
"Translation for the moon?", "[spoiler inside] Have you figure out the secret at…".

## GitHub index

`q=noita+eye`, 51 repositories. The 30 most recently pushed, with stars 0–3, include
`kylegrover/eyeyeye` (2026-11-30), `Macuyiko/noita-eyes` (2026-11-30), `SuSMonkeR/noita-eyes`
(2026-11-19), `EtienneMarec/NoitaEyeMessageResearch` (2026-11-08), `allthemalware/noiteyes`
(2026-10-22), `TheBlackTemple/NoMoreEyes` (2026-10-19), `FrobtheBuilder/eye-cipher-field-notes`
(2026-10-17), `lamia-zamia/Noita_eyes` (2026-10-14) — every one already in 2245's census
(S2245-24, -26, -30, -47, -48, -53, -55). No repository outside the census carries an eye README.

## Addendum: two more reads in the same session

**BWIKI `眼睛密文` (pageid 1924), 10:58Z.** Fetched for its comment module, not its body. Body
unchanged from S2248-28 (884 characters of readable text). The page state carries
`wgFlowThreadConfig` — bilibili's FlowThread comment extension — and a box reading
"请先登陆后发表评论". The read endpoint could not be discovered from the HTML (no `wikiId` or
`pageId` binding), and `api.biligame.com/comment/getCommentList?pageId=1924&pageType=0&sortType=1
&pageSize=10` answers **404** (5,671-byte HTML error page) on the single attempt made.

**Ciderhelm document, Parts 4–6 and 8–10** (`export?format=txt`, 257,308 B, one 307 redirect
followed): the unread half of the document. Part 4's inner-ring bifurcation is flagged by its own
author as "pretty sure… the wrong interpretation"; Part 9 adds a second Eastern Arabic 3, "at the
base of the platform … in reverse" (Discord member "Fleshy" credited for the 180° observation);
Part 10 lists undeciphered rune-like patterns in 3×3/4×4/5×5/7×7 shapes. Part 9 also prints the
wall inscription's grid as fifteen cells (`W H A T ␣ ␣ Y O U ␣ D E S E R`), which does not
reconcile with the "26 characters" the same text states.
