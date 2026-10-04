# Newton's English and Latin alchemical text: source screen

## Prespecified comparison

This completed source comparison uses three separate subtexts from Isaac Newton's
Keynes MS.28: the English Emerald Tablet, Latin Tabula Smaragdina and Latin
Commentarium. Text comes from the normalized transcription in
[The Chymistry of Isaac Newton](https://newton.dlib.indiana.edu/),
[manuscript ALCH00017](https://newton.dlib.indiana.edu/text/ALCH00017/normalized),
edited by William R. Newman, transcribed/encoded by John A. Johnson, electronic
publication June 2010; accessed 2026-10-04.

Alchemy provides a reason to choose this small historical corpus. There is no
verified evidence that the Eye messages quote this manuscript.

The [Kalevala predicate](HOMOPHONIC_KALEVALA_SCREEN.md) stays unchanged:
repeated ciphertext labels must denote the same normalized character;
different labels may share a character; maps may differ between bodies.
Each complete first-eight body is compared with every full-length window in
each individual subtext, in forward and reverse ciphertext order, under the
same four accent/spacing policies. This defines 192 cases. No window crosses
from one subtext into another, and the ninth is not numerically decoded.

Extraction removes explicitly marked catchwords, page numbers, editorial
labels and notes. It retains the chosen normalized edition's words and
authorial insertions, including its expansions and corrections; it does not
silently modernize spelling or choose alternative words to fit the ciphertext.
The site's [editorial practices](https://newton.dlib.indiana.edu/page/editorial-practices)
explain the distinction between its diplomatic and normalized readings.
Exact markup selectors and file identities were recorded before the screen in
`data/reference_texts/newton_ms28_manifest.json`.

Zero matches reject only these extracted subtexts under this stationary
character-decoding and framing model. It would not reject Latin, English,
alchemy, other translations, or other cipher mechanisms. Any survivor requires
further validation before being considered a decipherment.

## Local source handling

The edition's [terms](https://newton.dlib.indiana.edu/page/copyright) permit
research use and restrict redistribution. The downloaded HTML and complete
extracted transcriptions remain local and are excluded from Git. Our code,
source URLs, hashes, extraction rules and aggregate findings may be preserved
without publishing the transcription. Reproduction requires obtaining the
reference edition from its publisher subject to those terms.

## Result and checks

The screen completed on 2026-10-04 with **zero full-message matches**.

| Separate source section | Cases | Window comparisons | Full matches |
| --- | ---: | ---: | ---: |
| English Emerald Tablet | 64 | 63,120 | 0 |
| Latin Tabula Smaragdina | 64 | 52,464 | 0 |
| Latin Commentarium | 64 | 147,184 | 0 |
| Total | 192 | 262,768 | 0 |

Window comparisons overlap and repeat across policies and messages; they are
not independent observations and provide no p-value. There is no plaintext
candidate or general language exclusion.

The unchanged matcher had passed 33 synthetic checks, including comparison
with an independent direct mapping oracle. Two additional driver controls
check accent normalization and that section boundaries cannot create windows.
Independent source review checked the extractor and driver. ROOT checked all
192 unique case identities, complete offset counts, zero survivor counts and
empty examples. There was no independent rerun of the full corpus screen.

The [public result](../results/homophonic_newton_source_screen.json) contains
per-case counts, input/source hashes, policies and scope, without transcription
excerpts. The complete local result's SHA-256 is
`e91c235702def8317ad3ec50bb2678dabbf8098a1d1fff390525582abeb3d401`.

## Reproduction

Obtain the linked normalized HTML from its publisher, subject to its terms,
and save the exact snapshot as `data/reference_texts/newton_ms28_source.html`.
Its required SHA-256 is in the manifest. The extractor and driver reject
changed reference bytes. The extractor creates the three local text files
and manifest exclusively, so use a disposable checkout with the tracked
manifest moved aside before extraction, then compare the regenerated manifest
to the tracked one. Do not overwrite a source snapshot to force a match.

```text
python scripts/prepare_newton_ms28_reference_texts.py
python scripts/homophonic_newton_screen.py --self-test
python scripts/homophonic_newton_screen.py --started scratch/newton_reproduction_started.json --output scratch/newton_reproduction_result.json
```

Choose fresh marker/output paths. The driver writes the marker before reading
Eye input, decodes only the first eight physical records and leaves the ninth
numeric record withheld. Full local output can contain reference excerpts if
another experiment produces survivors; publishing those would require separate
consideration under the source terms.
