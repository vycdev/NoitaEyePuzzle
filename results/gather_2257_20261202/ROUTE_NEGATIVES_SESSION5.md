# Step 2257, session 5 — route negatives (2026-12-02, 15:34–15:44 UTC)

No new body was fetched and kept in this session. Every request below answered empty, an error, or only material
already read earlier in the step; each was a single request with a generic client name, and none was retried more
than twice. Responses are recorded here in place of a body, since a served body would carry a SHA-256 in
`MANIFEST.json`.

| service | request | response | consequence |
|---|---|---|---|
| HAL open archive API | `q=title_t:"Josse"` | 31 records, all on the printer Josse Bade | no copy of Lasry 2023 (Major Josse cipher) deposited |
| HAL open archive API | `q=authFullName_t:"Lasry"` | 10 unrelated theses/papers | same |
| arXiv API | `search_query=abs:"isomorph" AND abs:"cipher"` | HTML `403 Forbidden` stub, not an Atom feed | no listing read |
| OpenAlex works API | `search=isomorphs cryptanalysis` | empty body (rate limit) | no listing read |
| Semantic Scholar graph API | `query=isomorphs cryptanalysis` | HTTP 429 "Too Many Requests" | no listing read |
| cryptocellar.org Kryha index | `kryha/index.html` | links: `hitt2.pdf`, `hitt3.pdf`, `nr2417.pdf`, Q.E.D., patents, photographs | all already read in sessions 2–4; no 1931 Navy brochure |
| local residual file | `generated/gather_2257/advmil.txt` | one occurrence of "progressing" (unrelated sentence, printed p. 691) | not a body on this line |

Clock at the close of reading: 15:44 UTC, i.e. the continuation's 110-minute mark measured from the step's start at
13:54:58 UTC. Measured totals for the whole step: about 63 minutes reading, about 46 minutes writing; the 120-minute
reading floor was not reached, for the reasons itemised in `notes/gather/GATHER_2257.md`, Session 5.
