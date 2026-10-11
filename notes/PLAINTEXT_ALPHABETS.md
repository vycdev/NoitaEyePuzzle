# Plaintext alphabet inventory - October 11, 2026

This is source-only enumeration before another cipher attempt. No Eye inputs, font or translation payloads were opened; no cipher was executed. Exactly83 is a capacity requirement, not evidence that the developer used an inventory.

The complete standard ASCII/Python, codepage and whole keyboard inventories yield no83-symbol alphabet. Retained candidates include a whole Finnish institute punctuation-type list with explicit ASCII realization, plus the complete predeclared menu of whole Unicode punctuation-category unions; their provenance and typing/prose limitations remain explicit.

## Declared menu and counts

| Family | Membership declarations | Ordered declarations | Exact83 declarations |
|---|---:|---:|---:|
| ASCII | 5 | 10 | 0 |
| Python_named | 14 | 28 | 0 |
| Python_complete_components | 31 | 62 | 0 |
| Letter_digit_SPACE_category | 1188 | 2376 | 14 |
| Finnish_source_punctuation_types | 36 | 72 | 2 |
| Codepage | 126 | 252 | 0 |
| Keyboard_complete_layers | 54 | 108 | 0 |
| Keyboard_baseShift_categories | 1584 | 3168 | 32 |

Total: 3038 membership declarations / 6076 ordered declarations; 1659 distinct memberships and 3757 distinct orders. Retained: 13 memberships / 29 distinct ordered alphabets (19 equivalent retained declaration aliases). All rejected sizes and the complete declared menu are in the manifest-pinned ignored ALL_INVENTORIES.json.

Python constants use Python3.12.10 and Unicode categories use runtime UCD15.0.0. Python punctuation is the complete32-character C-locale group; string.printable has100 characters including five controls and becomes95 after whole control exclusion. [Python3.12 string constants](https://docs.python.org/3.12/library/string.html#string-constants).

P is the union of Pc,Pd,Pe,Pi,Pf,Po,Ps. In ASCII, nonempty sizes are Pc1,Pd1,Pe3,Po15,Ps3; Pi/Pf are empty. Every union of the five nonempty groups (including none) was enumerated, plus the complete C-locale punctuation group. The current Unicode18 report supplies category semantics; actual classification is pinned to UCD15.0.0. Po includes symbol-like ASCII characters such as @,#,%,&, so a category subset is a systematic hypothesis, not a natural keyboard standard. [Unicode UAX44](https://www.unicode.org/reports/tr44/#General_Category_Values).

The basic29 Finnish sets mean ASCII letters plus exactly the supplied six characters ÅÄÖåäö. The primary institute alphabet also lists parenthetical š/ž, explicitly included nationally; extended31 upper/lower/both sets were enumerated separately in source S/Z positions. Neither is an exhaustive Unicode inventory for names or loanwords. [Finnish institute alphabet](https://kielitoimistonohjepankki.fi/ohje/aakkoset/).

The institute collation guidance independently lists13 punctuation types. All were retained, using the explicit14-character ASCII realizations of comma,period,colon,semicolon,parentheses,quotationmark,apostrophe,exclamation,question,hyphen,slash,underscore,backslash. Parentheses contribute two characters. Curly variants/dashes in examples are not silently substituted. The2023 page cites the2022 SFS4600 standard; this is modern collation guidance, not a cipher alphabet or historical Noita statement. [Finnish institute punctuation types](https://kielitoimistonohjepankki.fi/ohje/aakkostus-merkit/).

## Exact83 ordered candidates

Each escaped JSON string below is the complete ordered inventory. RESULT.json and generated/SURVIVING_ALPHABETS.json also store every U+codepoint, UTF8 SHA256, source definition and alias. Different orders are distinct candidates.

### P83-001

Definition: `ASCII_both_digits1_space0_P_Pe+Po+Ps`; order `codepoint`; membership `M0373`; SPACE `False`.

```json
"!\"#%&'()*,./0123456789:;?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]abcdefghijklmnopqrstuvwxyz{}"
```

Inventory UTF8 SHA256: `df2a37e8450ff37c236d1939289115e61a0e69796750b9aa943a5dcac3ca36e4`.

No SPACE; normal word-separated prose needs a separate protocol. Does not include all six supplied Finnish accented letters. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-002

Definition: `ASCII_both_digits1_space0_P_Pe+Po+Ps`; order `source_original`; membership `M0373`; SPACE `False`.

```json
"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!\"#%&'()*,./:;?@[\\]{}"
```

Inventory UTF8 SHA256: `cb2a2067afe3057301c05c6455fb0aaab85599e9b022afd0076f392699fcf165`.

No SPACE; normal word-separated prose needs a separate protocol. Does not include all six supplied Finnish accented letters. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-003

Definition: `ASCII_both_digits1_space1_P_Pc+Pd+Pe+Po`; order `codepoint`; membership `M0391`; SPACE `True`.

```json
" !\"#%&')*,-./0123456789:;?@ABCDEFGHIJKLMNOPQRSTUVWXYZ\\]_abcdefghijklmnopqrstuvwxyz}"
```

Inventory UTF8 SHA256: `d59e0f350d63305dcf687420f14bcff196e904cf78c7f5933f6afaa78c480268`.

Asymmetric opening/closing bracket membership from complete categories. Does not include all six supplied Finnish accented letters. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-004

Definition: `ASCII_both_digits1_space1_P_Pc+Pd+Pe+Po`; order `source_original`; membership `M0391`; SPACE `True`.

```json
"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 !\"#%&')*,-./:;?@\\]_}"
```

Inventory UTF8 SHA256: `daf88d86bf732a0689c204f78608944f8ae50ea9958c2f53c4f2ad03a282f4b7`.

Asymmetric opening/closing bracket membership from complete categories. Does not include all six supplied Finnish accented letters. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-005

Definition: `ASCII_both_digits1_space1_P_Pc+Pd+Po+Ps`; order `codepoint`; membership `M0403`; SPACE `True`.

```json
" !\"#%&'(*,-./0123456789:;?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\_abcdefghijklmnopqrstuvwxyz{"
```

Inventory UTF8 SHA256: `ce1181fd478fac639f61b3a0cad4817afe99302ef05c5955e2a40078ac842c5f`.

Asymmetric opening/closing bracket membership from complete categories. Does not include all six supplied Finnish accented letters. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-006

Definition: `ASCII_both_digits1_space1_P_Pc+Pd+Po+Ps`; order `source_original`; membership `M0403`; SPACE `True`.

```json
"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 !\"#%&'(*,-./:;?@[\\_{"
```

Inventory UTF8 SHA256: `257e8eaa1a7a38a51ead974e67d099e936dde0c111674609a6592ec3a3450894`.

Asymmetric opening/closing bracket membership from complete categories. Does not include all six supplied Finnish accented letters. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-007

Definition: `Finnish_both_digits1_space0_P_Po`; order `codepoint`; membership `M0746`; SPACE `False`.

```json
"!\"#%&'*,./0123456789:;?@ABCDEFGHIJKLMNOPQRSTUVWXYZ\\abcdefghijklmnopqrstuvwxyz\u00c4\u00c5\u00d6\u00e4\u00e5\u00f6"
```

Inventory UTF8 SHA256: `039acdba1849d6d7e8d1f4c0048a247e68dee6414e851f7f19e6638ad1c7dedf`.

No SPACE; normal word-separated prose needs a separate protocol. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-008

Definition: `Finnish_both_digits1_space0_P_Po`; order `source_original`; membership `M0746`; SPACE `False`.

```json
"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6\u00e5\u00e4\u00f60123456789!\"#%&'*,./:;?@\\"
```

Inventory UTF8 SHA256: `5b56027b55e35b6bbd5ea575cae91dfefb26e2161a07701a982ac82d85051426`.

No SPACE; normal word-separated prose needs a separate protocol. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-009

Definition: `Finnish_extended_both_digits0_space0_P_Pe+Po+Ps`; order `codepoint`; membership `M1096`; SPACE `False`.

```json
"!\"#%&'()*,./:;?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]abcdefghijklmnopqrstuvwxyz{}\u00c4\u00c5\u00d6\u00e4\u00e5\u00f6\u0160\u0161\u017d\u017e"
```

Inventory UTF8 SHA256: `63fc33062ccc240448fc2007c5252edf96102f010a8675a738927c2f3f9d736e`.

No SPACE; normal word-separated prose needs a separate protocol. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-010

Definition: `Finnish_extended_both_digits0_space0_P_Pe+Po+Ps`; order `source_original`; membership `M1096`; SPACE `False`.

```json
"abcdefghijklmnopqrs\u0161tuvwxyz\u017e\u00e5\u00e4\u00f6ABCDEFGHIJKLMNOPQRS\u0160TUVWXYZ\u017d\u00c5\u00c4\u00d6!\"#%&'()*,./:;?@[\\]{}"
```

Inventory UTF8 SHA256: `4759ed7113622f84fc3139f3d3dad12c36f74ca450680ae69f02e5d93db14be5`.

No SPACE; normal word-separated prose needs a separate protocol. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-011

Definition: `Finnish_extended_both_digits0_space1_P_Pc+Pd+Pe+Po`; order `codepoint`; membership `M1116`; SPACE `True`.

```json
" !\"#%&')*,-./:;?@ABCDEFGHIJKLMNOPQRSTUVWXYZ\\]_abcdefghijklmnopqrstuvwxyz}\u00c4\u00c5\u00d6\u00e4\u00e5\u00f6\u0160\u0161\u017d\u017e"
```

Inventory UTF8 SHA256: `af209da0e76f801a8f1412d19a150f1bfd3d504f7bb55b664bece81160bbaa0d`.

Asymmetric opening/closing bracket membership from complete categories. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-012

Definition: `Finnish_extended_both_digits0_space1_P_Pc+Pd+Pe+Po`; order `source_original`; membership `M1116`; SPACE `True`.

```json
"abcdefghijklmnopqrs\u0161tuvwxyz\u017e\u00e5\u00e4\u00f6ABCDEFGHIJKLMNOPQRS\u0160TUVWXYZ\u017d\u00c5\u00c4\u00d6 !\"#%&')*,-./:;?@\\]_}"
```

Inventory UTF8 SHA256: `d2934ef5858276344839a2d558eaaef4cefb1a1b23ef416c38e5dc5e1ff230d3`.

Asymmetric opening/closing bracket membership from complete categories. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-013

Definition: `Finnish_extended_both_digits0_space1_P_Pc+Pd+Po+Ps`; order `codepoint`; membership `M1128`; SPACE `True`.

```json
" !\"#%&'(*,-./:;?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\_abcdefghijklmnopqrstuvwxyz{\u00c4\u00c5\u00d6\u00e4\u00e5\u00f6\u0160\u0161\u017d\u017e"
```

Inventory UTF8 SHA256: `6e7a901401cf29f52d2612d9ec404fb73b5d573efc37ee6f4fbcd130358112f2`.

Asymmetric opening/closing bracket membership from complete categories. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-014

Definition: `Finnish_extended_both_digits0_space1_P_Pc+Pd+Po+Ps`; order `source_original`; membership `M1128`; SPACE `True`.

```json
"abcdefghijklmnopqrs\u0161tuvwxyz\u017e\u00e5\u00e4\u00f6ABCDEFGHIJKLMNOPQRS\u0160TUVWXYZ\u017d\u00c5\u00c4\u00d6 !\"#%&'(*,-./:;?@[\\_{"
```

Inventory UTF8 SHA256: `66092170906a1ed0c6c311107fecf56eaa569be6a13c5790fd4e7b48a716369a`.

Asymmetric opening/closing bracket membership from complete categories. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-015

Definition: `Finnish_both_digits1_space1_full13types`; order `codepoint`; membership `M1223`; SPACE `True`.

```json
" !\"'(),-./0123456789:;?ABCDEFGHIJKLMNOPQRSTUVWXYZ\\_abcdefghijklmnopqrstuvwxyz\u00c4\u00c5\u00d6\u00e4\u00e5\u00f6"
```

Inventory UTF8 SHA256: `9a992d0fb7c723443ccba58a617377e99abab268f348009d7c07ede6cd1568c8`.

All13 institute-listed punctuation types; ASCII realization is an explicit assumption, not the source standard byte inventory. Modern collation guidance and this letter/digit/SPACE combination do not identify a Noita plaintext alphabet.

### P83-016

Definition: `Finnish_both_digits1_space1_full13types`; order `source_original`; membership `M1223`; SPACE `True`.

```json
"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6\u00e5\u00e4\u00f60123456789 ,.:;()\"'!?-/_\\"
```

Inventory UTF8 SHA256: `cc9f6ba9c74393c1b9446d15734bbf6005ed368fac4b1963d1d710f6ab924e6d`.

All13 institute-listed punctuation types; ASCII realization is an explicit assumption, not the source standard byte inventory. Modern collation guidance and this letter/digit/SPACE combination do not identify a Noita plaintext alphabet.

### P83-017

Definition: `FI_0000040B_direct_both_digits1_space0_P_Pc+Po`; order `codepoint`; membership `M1593`; SPACE `False`.

```json
"!\"#%&'*,./0123456789:;?ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz\u00a7\u00c4\u00c5\u00d6\u00e4\u00e5\u00f6"
```

Inventory UTF8 SHA256: `ddff23d951482625a1f747f205b6006d93e9a223461c74ce6205bce4514dfd16`.

No SPACE; normal word-separated prose needs a separate protocol. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-018

Definition: `FI_0000040B_direct_both_digits1_space0_P_Pc+Po`; order `source_original`; membership `M1593`; SPACE `False`.

```json
"\u00a71234567890qwertyuiop\u00e5asdfghjkl\u00f6\u00e4'zxcvbnm,.!\"#%&/?QWERTYUIOP\u00c5ASDFGHJKL\u00d6\u00c4*ZXCVBNM;:_"
```

Inventory UTF8 SHA256: `e3d875100f6a0ce65db5411fea9e23d1eec8fc9a64da4ee00fc764b1dc17e161`.

No SPACE; normal word-separated prose needs a separate protocol. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-019

Definition: `FI_0000040B_direct_both_digits1_space0_P_Pd+Po`; order `codepoint`; membership `M1594`; SPACE `False`.

```json
"!\"#%&'*,-./0123456789:;?ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz\u00a7\u00c4\u00c5\u00d6\u00e4\u00e5\u00f6"
```

Inventory UTF8 SHA256: `692afe15ef9d4d6a431877ed02b2cf15642adfbe30c511a508ef50bc1e7d53c5`.

No SPACE; normal word-separated prose needs a separate protocol. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-020

Definition: `FI_0000040B_direct_both_digits1_space0_P_Pd+Po`; order `source_original`; membership `M1594`; SPACE `False`.

```json
"\u00a71234567890qwertyuiop\u00e5asdfghjkl\u00f6\u00e4'zxcvbnm,.-!\"#%&/?QWERTYUIOP\u00c5ASDFGHJKL\u00d6\u00c4*ZXCVBNM;:"
```

Inventory UTF8 SHA256: `b13fc15fb458babf204c29ea35a41c65a92539b836b8a4d86760c2fa79a3d708`.

No SPACE; normal word-separated prose needs a separate protocol. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-021

Definition: `FI_0000040B_direct_both_digits1_space0_P_Pe+Po`; order `codepoint`; membership `M1596`; SPACE `False`.

```json
"!\"#%&')*,./0123456789:;?ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz\u00a7\u00c4\u00c5\u00d6\u00e4\u00e5\u00f6"
```

Inventory UTF8 SHA256: `53046414bd385a1fa95bd44da04ba4a0061bfbdfc47664445d4dc96c838b4fd0`.

No SPACE; normal word-separated prose needs a separate protocol. Asymmetric opening/closing bracket membership from complete categories. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-022

Definition: `FI_0000040B_direct_both_digits1_space0_P_Pe+Po`; order `source_original`; membership `M1596`; SPACE `False`.

```json
"\u00a71234567890qwertyuiop\u00e5asdfghjkl\u00f6\u00e4'zxcvbnm,.!\"#%&/)?QWERTYUIOP\u00c5ASDFGHJKL\u00d6\u00c4*ZXCVBNM;:"
```

Inventory UTF8 SHA256: `6886b8566a092301c62eb66b294fe60f589b4dd6353016f69f48220916d6d01a`.

No SPACE; normal word-separated prose needs a separate protocol. Asymmetric opening/closing bracket membership from complete categories. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-023

Definition: `FI_0000040B_direct_both_digits1_space0_P_Po+Ps`; order `codepoint`; membership `M1608`; SPACE `False`.

```json
"!\"#%&'(*,./0123456789:;?ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz\u00a7\u00c4\u00c5\u00d6\u00e4\u00e5\u00f6"
```

Inventory UTF8 SHA256: `c6f6ba3baf9cc6476062424fde4f90748290f15af96835faeaf6b72de35585a9`.

No SPACE; normal word-separated prose needs a separate protocol. Asymmetric opening/closing bracket membership from complete categories. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-024

Definition: `FI_0000040B_direct_both_digits1_space0_P_Po+Ps`; order `source_original`; membership `M1608`; SPACE `False`.

```json
"\u00a71234567890qwertyuiop\u00e5asdfghjkl\u00f6\u00e4'zxcvbnm,.!\"#%&/(?QWERTYUIOP\u00c5ASDFGHJKL\u00d6\u00c4*ZXCVBNM;:"
```

Inventory UTF8 SHA256: `0d9e518cb3756eff5402ec285f0faf22b46a3b74c96b7d160d5b39962334726a`.

No SPACE; normal word-separated prose needs a separate protocol. Asymmetric opening/closing bracket membership from complete categories. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-025

Definition: `FI_0000040B_direct_both_digits1_space1_P_Po`; order `codepoint`; membership `M1621`; SPACE `True`.

```json
" !\"#%&'*,./0123456789:;?ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz\u00a7\u00c4\u00c5\u00d6\u00e4\u00e5\u00f6"
```

Inventory UTF8 SHA256: `c28c7bab3dfa08aab5430cc462c798ef1c58945dc4a3b965e9a89dd6da6f2565`.

Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-026

Definition: `FI_0000040B_direct_both_digits1_space1_P_Po`; order `source_original`; membership `M1621`; SPACE `True`.

```json
"\u00a71234567890qwertyuiop\u00e5asdfghjkl\u00f6\u00e4'zxcvbnm,. !\"#%&/?QWERTYUIOP\u00c5ASDFGHJKL\u00d6\u00c4*ZXCVBNM;:"
```

Inventory UTF8 SHA256: `e487a3d51c365e774736651d921c126f538867719b0c1705a9473ba3222a797d`.

Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-027

Definition: `US_00000409_direct_both_digits1_space0_P_Pe+Po+Ps`; order `source_original`; membership `M0373`; SPACE `False`.

```json
"1234567890qwertyuiop[]\\asdfghjkl;'zxcvbnm,./!@#%&*()QWERTYUIOP{}ASDFGHJKL:\"ZXCVBNM?"
```

Inventory UTF8 SHA256: `f7541f80db221ca9a5db57ff587f30c23f27bead20a98260d8918f4b8d3eba90`.

No SPACE; normal word-separated prose needs a separate protocol. Does not include all six supplied Finnish accented letters. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-028

Definition: `US_00000409_direct_both_digits1_space1_P_Pc+Pd+Pe+Po`; order `source_original`; membership `M0391`; SPACE `True`.

```json
"1234567890-qwertyuiop]\\asdfghjkl;'zxcvbnm,./ !@#%&*)_QWERTYUIOP}ASDFGHJKL:\"ZXCVBNM?"
```

Inventory UTF8 SHA256: `1b72124d6d9d2909ef178a16b94531cf1a9dea664863cbe6590972ba0139e1e4`.

Asymmetric opening/closing bracket membership from complete categories. Does not include all six supplied Finnish accented letters. Systematic whole-category union, not an independently identified developer/typing alphabet.

### P83-029

Definition: `US_00000409_direct_both_digits1_space1_P_Pc+Pd+Po+Ps`; order `source_original`; membership `M0403`; SPACE `True`.

```json
"1234567890-qwertyuiop[\\asdfghjkl;'zxcvbnm,./ !@#%&*(_QWERTYUIOP{ASDFGHJKL:\"ZXCVBNM?"
```

Inventory UTF8 SHA256: `19ad136f5f278dc3909bd73b8c44a9dda81d9a5e819a5c6c8925c14709afb0a2`.

Asymmetric opening/closing bracket membership from complete categories. Does not include all six supplied Finnish accented letters. Systematic whole-category union, not an independently identified developer/typing alphabet.

## Standard capacities and limitations

| Inventory | Unique symbols |
|---|---:|
| ASCII graphical33..126 |94|
| ASCII printable32..126 / control-free7bit |95|
| Python uppercase/lowercase |26 each|
| Python both-case letters |52|
| Supplied Finnish uppercase/lowercase |29 each|
| Basic29 Finnish both-case letters |58|
| Extended31 Finnish both-case letters |62|
| Whole13 punctuation types, explicit ASCII realizations |14|
| ASCII bothcase + digits + full punctuation, no SPACE / SPACE |94 /95|
| Finnish bothcase + digits + full punctuation, no SPACE / SPACE |100 /101|

Codepages are independently checked against all256 literal mappings from official Unicode-hosted tables. Undefined bytes remain undefined and count as a source-capacity caveat; no replacement glyphs are inserted. Only whole0..255,0..127,32..126,128..255,128..159,160..255 blocks and raw/Cc-Cf-free/Python-isprintable filters were used. CP437 low bytes follow the Unicode mapping controls, not alternative screen-glyph folklore. Latin1 and ISO8859-1 aliases are retained as provenance, then deduplicated. [CP1252](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP1252.TXT), [CP850](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/PC/CP850.TXT), [CP437](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/PC/CP437.TXT), [ISO8859-1](https://www.unicode.org/Public/MAPPINGS/ISO8859/8859-1.TXT), [ISO8859-15](https://www.unicode.org/Public/MAPPINGS/ISO8859/8859-15.TXT).

US direct base+Shift gives95. Finnish complete four-level union gives104 direct symbols and109 including dead spacing marks; whole listed dead compositions are a separate capacity policy. Full modifier-layer unions were enumerated with no selective keys. Category-filtered base+Shift hypotheses are explicitly separate from the complete keyboard. Current Microsoft diagrams are Windows11 Enterprise26H2, not authenticated2020 Noita keyboards. CapsLock variants and arbitrary composed typing sequences remain outside this bounded inventory. [Microsoft keyboard index](https://learn.microsoft.com/en-us/globalization/windows-keyboard-layouts), [US diagram](https://learn.microsoft.com/en-us/globalization/keyboards/kbdus_7.html), [Finnish diagram](https://learn.microsoft.com/en-us/globalization/keyboards/kbdfi.html).

The user-supplied font capacities11/35/96/240/242/255 and English translation93 were recorded as already excluded and not rerun. Archive/font/runtime usage and historical developer alphabet choice remain unexamined.

## Reproduction

Dependencies: Python3.12 standard library, runtime Unicode15.0.0, the pinned primary keyboard-layer receipt. Official mapping texts are data only and never executed. Use a fresh output directory; restoration URLs/raw hashes are in INPUTS.json and generated_manifest.

```text
python scripts/enumerate_plaintext_alphabets.py --root . --out results/plaintext_alphabets_REGEN --stage acquire
python scripts/enumerate_plaintext_alphabets.py --root . --out results/plaintext_alphabets_REGEN --stage enumerate --note notes/PLAINTEXT_ALPHABETS_REGEN.md
```

For offline regeneration, restore only the exact five manifest-pinned mapping text files under the new generated directory. No cipher/null/key-fitting experiment is included.

The compact tracked registry is [ALPHABETS.json](../results/plaintext_alphabets_20261011/ALPHABETS.json), schema `plaintext_alphabet_registry_v1`, with29 stable ordered IDs P83-001..029 and13 distinct memberships. P83-015 is the codepoint order of the whole Finnish13-type candidate; P83-016 retains the predeclared component order. Codepoint is the primary fixed order. The source-type candidate has an independent whole-list provenance; category-union candidates remain weaker systematic alternatives. None has been adopted or tested as a developer plaintext alphabet here.

The original executed enumeration source is pinned separately from a later portable-helper correction. That correction adds the independently pinned institute-definition receipt, removes a historical failed-preparation snapshot from fresh-clone dependencies, and emits the same compact registry. All6,076 declaration records and29 survivor records were checked byte-for-data equality under unchanged enumeration definitions; no numerical claim changed. See SOURCE_PORTABILITY_NOTE.json and the manifest-pinned PORTABILITY_CHECK.json.

## Published encoding-alphabet addition — October 11

The complete [Wolt BlurHash TypeScript digitCharacters array](https://github.com/woltapp/blurhash/blob/master/TypeScript/src/base83.ts)
supplies one independently ordered83-character set. Its whole source-defined
order is P83-030; no subset,padding or reordering was selected:

```json
"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~"
```

It contains62 ASCII letters/digits and21 punctuation characters. Literal size
is83 UTF8 bytes; SHA256
`e3b34a37250506e223dbc823df8169301b6a4726e28e11b83a12c41a596e51c0`.
There is0 complete-set/order match among P83-001..029. This is an encoding
digit alphabet,with no verified Noita use or pre2020 author connection.
SPACE and ÅÄÖ/åäö are absent; do not fold accents or remove spaces to force
membership. All380 existing unchanged crib hypotheses are unsupported.

Use the [original29-order registry](../results/plaintext_alphabets_20261011/ALPHABETS.json)
and the [P83-030 supplement](../results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json)
as the globally fixed catalog for future attempts:14 memberships/30 orders.
Historical registry bytes,enumeration counts and cipher receipts stay unchanged.
Later eligibility checks must state which fixed orders apply; an unsupported
crib is not an executed decryption. The new order's identity ciphertext-autokey
body reading,L1..10,found0 coherent outputs in90 actually read bodies,with90
contextual reencryption checks. That result closes those exact interpretations,
not P83-030 or the whole family. Source code was read as data and not executed.

[Controls,receipt and portable regeneration](../results/tier1_base83_alphabet_bodies_20261011/FRESH_REGEN.md).
