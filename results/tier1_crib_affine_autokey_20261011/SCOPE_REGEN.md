# Affine ciphertext-autokey fixed83 crib scope

p[t]=A*(y[t]-y[t-1])+B mod83, A=1..82, y[-1]=V, y[t]=c[t+1]

y[t]=previous_y+inverse(A)*(p[t]-B) mod83, previous_y=V initially

Earliest lexicographic pair1<=t<u with distinct untransformed F83 gap residues; A=(p[t]-p[u])*inverse(g[t]-g[u]) mod83; reject A0; B=p[t]-A*g[t]; V=y[0]-inverse(A)*(p[0]-B)

All29 imported ordered83 inventories and exactlyG01..G08 are unchanged. Unsupported or whole-crib-too-long rows derive no key. c0 ignored metadata; c1 phase0; header15 carries actual c15 state into body c16; one shared complete(A,B,V) reset per original message. No padding or dropped text.

The earliest pair is ordered lexicographically over1<=t<u; differences are canonical-coordinate signed gaps reduced in F83, so a distinct pair has an invertible denominator. A0 is rejected. No distinct gap leaves parameters undetermined; no key is guessed. Complete rejected keys and contradiction positions stay in generated assumptions.

Four known numeric synthetic parameter/plaintext fixtures and independent prefix-sum/Fermat arithmetic precede Eye. Ordinary full/from-text and carried-body reencryption are distinct from numeric replay. Repeating shared-opening constraints is a crib hit only, not independent verification. ValueB deliberately proves that repeats are allowed by this model.

Portable fresh-directory commands:

```text
python scripts/tier1_crib_affine_autokey.py --root <ROOT> --out <FRESH_OUT> --stage prepare
python scripts/tier1_crib_affine_autokey.py --root <ROOT> --out <FRESH_OUT> --stage run
python scripts/tier1_crib_affine_autokey.py --root <ROOT> --out <FRESH_OUT> --stage read
python scripts/tier1_crib_affine_autokey.py --root <ROOT> --out <FRESH_OUT> --stage finalize
```

If hits exist, read each candidate's all9 FULL/header15/BODY outputs before marking its ID with --stage mark --ids C0001,... --assessment <literal assessment>. No unseen candidates receive read credit. A coherent uncribbed passage requires immediate notification and ordinary reencryption; compatibility/printability is not SIGNAL.

INPUTS pins exact source and input revisions. RESULT.generated_manifest pins ignored source,registry,controls,capacity,all assumption rows and transcript/inspection outputs. No source edit after actual Eye access; no new historical supplied-word trial credit.
