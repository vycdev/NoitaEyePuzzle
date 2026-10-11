Python3.11+ standard library, no PRNG, no source fetch or historical-code execution.

```powershell
python -X utf8 scripts/tier1_base83_alphabet_bodies.py prepare --input-root <EXACT_INPUT_REPOSITORY>
python -X utf8 scripts/tier1_base83_alphabet_bodies.py run --input-root <EXACT_INPUT_REPOSITORY>
python -X utf8 scripts/tier1_base83_alphabet_bodies.py show --start 1 --stop 4
python -X utf8 scripts/tier1_base83_alphabet_bodies.py show --start 4 --stop 7
python -X utf8 scripts/tier1_base83_alphabet_bodies.py show --start 7 --stop 11
```

Each shown lag emits all9 complete literal UTF8 bodies. After actually reading an untruncated batch, use mark with the same range and a literal --confirmation. Only then finalize. Computed unread flags in the original BODIES packet remain unchanged. Metadata/header/complete primer are never recovered. Registration and exact whole-crib membership checks precede canonical access; original29 registry is never edited.
