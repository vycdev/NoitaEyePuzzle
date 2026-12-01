# WarFairy workbook inspection — method, scope and access gap

Object: `WarFairy_Eye_Data_Conversion_Sets.xls`, the Drive file linked from Toboter's Progress Sources and credited as S2202-23 / F2202-23.

## Method

1. Downloaded the public Drive file to a repository-local generated path (126,976 bytes; deleted after inspection).
2. `olefile` lists one `Workbook` stream (122,208 bytes); the container is OLE/BIFF8, summary strings “Whiskey Fox”, “Microsoft Excel 97-Tabelle”.
3. `xlrd` opened the workbook and returned **one** sheet, `Finished Conversion` (108 × 138). The visible string cells are section labels and panel labels only.
4. `strings` over the container shows the tab labels `GENERAL`, `Finished Conversion`, `BASE10`, `ASCI +32 OFFSET`, `ASCI + 33 OFFSET`, `PRIME CODE`, `Prime Plus 0/1`, `Hexadecimal`, `Hex to Octet`, and the cell text `Kamran Awan`.
5. No formula or numeric block was evaluated; no sheet was exported as data.

## Result

- No introduction, read-me, help or revision prose is present in the readable string cells.
- The readable sheet is a conversion table with a `BASE10` header and alternating row labels `East 1`, `West 1`, `East 2` … `East 5`.
- The `GENERAL` sheet named in the stream could not be opened by `xlrd`. This is an **access gap**: the report does not claim that sheet is empty, only that no help text was found in the accessible cells.

## Limits

- LibreOffice/ssconvert/Excel were not available and no converter was installed.
- The workbook's upload date and the relation between “Kamran Awan” and “Whiskey Fox” are still unknown; the properties only self-report July 2021 creation/save.
- A Google Sheets export of the same file might expose the missing tabs and is the natural next retrieval step.
