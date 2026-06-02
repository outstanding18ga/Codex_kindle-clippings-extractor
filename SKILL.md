---
name: kindle-clippings-extractor
description: Extract and clean original excerpts from Kindle My Clippings.txt files by book title. Use when the user provides a Kindle clippings file and asks to extract one book's highlights/notes as plain original text, remove page/location/book metadata, preserve original paragraph boundaries, clean obvious export/OCR artifacts, perform careful OCR typo analysis when the extracted text has corrupted years/digits/Chinese characters/punctuation, and return or save the resulting excerpts.
---

# Kindle Clippings Extractor

## Workflow

1. Confirm the source clipping file and target book title from the user request.
   - Default source: the exact `My Clippings.txt` path supplied by the user.
   - Match entries whose first line contains the target book title.
2. Parse by Kindle's `==========` separator. For each matching entry:
   - Ignore the title line.
   - Ignore the metadata line containing highlight/note location, page, and date.
   - Ignore the blank separator line after metadata.
   - Keep only the excerpt body.
3. Preserve the body text as much as possible.
   - Do not summarize, reorder, merge unrelated entries, translate, or rewrite.
   - Keep line breaks inside each clipping when present.
   - Separate clipping entries with a single blank line unless the user asks for another format.
4. Clean only obvious noise first.
   - Remove Kindle/page/location/book metadata.
   - Remove export fragments such as `EPUB...content">`, `EPUB...ss="content">`, or bare `EPUB...`.
   - Fix only clearly accidental typos or mojibake when the intended original is unambiguous.
   - Do not "polish" style or normalize wording.
5. If the output still contains many OCR-like errors, do a second-pass original-text analysis instead of stopping at extraction.
   - Compare suspicious text against nearby context before editing.
   - Fix only errors that are obvious from context or can be verified from reliable public facts.
   - Keep excerpt order and blank-line separation unchanged.
   - Do not silently invent missing text when the intended original is not clear.
6. Validate before returning.
   - Count extracted entries.
   - Search the output for forbidden metadata/noise patterns: `==========`, `Kindle`, `位置`, `页码`, `标注`, and `EPUB`.
   - Also search for common OCR leftovers listed below.
   - If the title appears in the output only as normal prose, leave it; if it is a copied clipping header, remove it.

## Deep OCR Cleanup

Use this pass when the user says the extracted original still has problems, or when inspection shows corrupted dates, quantities, Chinese words, or punctuation.

Common fixes, when context clearly supports them:

- Empty digit placeholders: `201()` -> `2010年`, `15()` -> `150万件`, `45()` -> `450万件`, `400()` -> `4000亿日元`.
- OCR character confusions: `部F` -> `部下`, `冋答` -> `回答`, `拉冋/冋到` -> `拉回/回到`, `口己/白己` -> `自己`, `每夭` -> `每天`, `不耍/耍想` -> `不要/要想`.
- Less obvious but common PDF OCR artifacts: `所冇` -> `所有`, `髙` -> `高`, `冃标` -> `目标`, `匸作` -> `工作`, `貞正` -> `真正`, `迫求/迫究` -> `追求/追究`, `釆` -> `采`, `増` -> `增`, `來` -> `来`, `嚴` -> `最` only when the phrase clearly requires it.
- Broken punctuation and quotes: stray `"` at sentence ends, `°`, `〉`, `:，`, `。，`, `，。`, `、如果`, halfwidth `.` or `,` between Chinese clauses, and missing periods in strings like `重要如果`, `汇报如果`, `想的如果`, `采纳这时候`.
- Broken Chinese line wraps: remove spaces between Chinese characters introduced by PDF/Kindle wrapping, such as `获 得`, `顾 客`, `冬 天`, while preserving meaningful spaces around English product names.
- Damaged proper nouns and facts: verify before changing when possible. For example, in `经营者养成笔记`, `201()` in the HEATTECH sales paragraph is `2010年`, and 柳井正 leaving a first job after `不到"）个月` can be corrected to `不到9个月` only after contextual or external verification.

Do not apply these as blind global replacements across every book. Use them as a checklist for inspection, then edit only confirmed cases.

Suggested validation patterns after deep cleanup:

```text
EPUB|==========|^- 您|Kindle|页码|标注
[�□￼匚冋夭耍釆來嚴増渓貝貞冇髙冃匸]
I9W|__|\(\)|201\(\)|400\(\)|15\(\)|45\(\)
与N|并口|认其|迫求|可•行|增加一|所冇|之肩|半成|匸作|迫究
[°〉]|:，|。，|、。|，。|、如果|重要如果|汇报如果|想的如果
```

## Script

Use `scripts/extract_clippings.py` for repeatable extraction:

```bash
python scripts/extract_clippings.py --source "C:\path\to\My Clippings.txt" --title "书名" --output "C:\path\to\output.txt"
```

Options:

- `--source`: required path to `My Clippings.txt`.
- `--title`: required substring to match against each clipping title line.
- `--output`: optional output path. If omitted, print cleaned text to stdout.
- `--include-notes`: include entries that look like notes as well as highlights. By default, the script keeps any matching entry with body text because Kindle exports highlights and notes in the same structure.

## Delivery

If the user asks to "返回原文", provide the cleaned text directly when it is short. For long outputs, save a `.txt` file in the task output directory and link it, while reporting the number of extracted entries and the validation result.
