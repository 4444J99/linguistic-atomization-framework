# Corpus provenance and licence notices

The MIT licence in the repository root covers LingFrame's **code and documentation**. It does
**not** cover the texts in `corpus/`. Each corpus file keeps the status it had at its source.
The corpus is **not** entirely public domain. This file records what is known about each group
of files. It is a provenance record, not legal advice. Where a status has not been verified it is
marked as such.

The `corpus/` directory is not included in the `lingframe` wheel or sdist.

## 1. Public-domain transcriptions (most files)

Most files are transcriptions, mainly from Project Gutenberg and sacred-texts.com, of works and
translations first published before 1931. These are in the public domain in the United States.
Copyright terms differ in other countries. Some files still carry the Project Gutenberg header and
licence; Project Gutenberg's trademark terms apply to copies distributed with that header (see the
licence text inside those files). The source of each file is listed in `corpus_index.yaml`.

For files carrying a Project Gutenberg header, the index records its eBook number in `source`
and its exact title in `gutenberg_title`. Use `gutenberg_translator` only when the header credit
differs from the display credit, including `null` when the header gives no translator. CI checks
these values against the file preamble. A stripped header cannot establish source identity.

### Pagination labels removed (2026-12-16)

The Sacred Texts label `[paragraph continues]` was removed from the start of 89 lines in
`chinese-classical/tao-te-ching/english_goddard_1919.txt`,
`chinese-classical/tao-te-ching/english_medhurst_1905.txt`,
`japanese/kojiki/english_chamberlain_1919.txt` and `sanskrit/bhagavad-gita/english_telang_1882.txt`.
No other wording changed. The footnote markers in the Kojiki and Telang files were removed on 2026-12-17
(below); the notes remain.

### Page markers, image captions and footnote digits removed (2026-12-16)

Both files are in `chinese-classical/tao-te-ching/`. Every change is a deletion.

- **`english_goddard_1919.txt`**: 3 lines of `Click to enlarge` captions, 21 lines holding only page
  markers, 17 in-text footnote markers (digits, one garbled as `[xr. 7}` and one as a stray
  quotation mark for note 12) and one stray `}` in endnote 7. Checked against a scan of the Brentano's,
  New York printing, copyright 1919
  ([archive.org](https://archive.org/details/laotzustaoandwu00laogoog), where the record says 1935;
  PDF SHA-1 `53d6596fca77b0481aac95ec2274405b977f5937`), which prints `*` for the two page footnotes.
- **`english_medhurst_1905.txt`**: 2 lines of `Click to enlarge` captions, 37 page-marker lines (nine with Roman numerals),
  5 page markers inside sentences and 246 in-text footnote markers. Checked against two copies of the
  1905 printing: [first](https://archive.org/details/taotehkingshorts00laoz) (PDF SHA-1
  `3a2450b31563582ef48ac535a696f1b8e4091439`) and
  [second](https://archive.org/details/taotehking01laoz) (PDF SHA-1
  `cacc6f3c27a559748fd85d74542fa005da5cd76a`). Three of the digits (after "motiveless.",
  "indispensable servant." and "proves at the last;") have no marker in either copy.

The notes themselves, their `page:note` labels and Goddard's numbered endnotes (printed in the book)
are kept. Some transcription errors remain, and lines split at page breaks were not rejoined.

### Footnote markers removed from the Telang Gita (2026-12-17)

`sanskrit/bhagavad-gita/english_telang_1882.txt`: 2,070 in-text footnote markers removed on 482
lines, each with the space before it except two (`himself 1by`, `nature 7as`), where that space is all
that separates the words. One more space was deleted
where the text had `actions 4 .` (printed page 240), leaving `actions.`. Nothing else changed. The index now counts 3,307 lines, not 3,306:
the file has no final newline, so this is a change of counting, not of the file. Checked against
a scan of the Clarendon Press, Oxford printing of 1882
([archive.org](https://archive.org/details/bhagavadgtwi00tela), PDF SHA-1
`54e195739b641a4d1d50765c92b0a8c8506d1499`). The digit groups in the text were paired with
the `page:note` labels, and each one outside the file header was then read on a crop or page image of
the scan.

- **Kept, 111 digit groups in the text:** 57 chapter, stanza, sutra and section numbers; 39 page
  references; 7 dates; 4 verse totals; 2 digits in the file header; and the `1` in `1 am born of a
  Sûdra womb` and `1 have heard about penance`, where print has the pronoun `I`. Digits in headings,
  the contents line, note labels and the notes themselves were not candidates and are unchanged.
- **Markers and notes:** 2,059 of the removed markers are the reference to a labelled note, 9 repeat a
  reference to a note on the same page, and 2 belong to notes `11:2` and `16:1`, which are printed but
  missing from the text.
- **Transcription gaps, not fixed:** notes `14:1` and `14:2` have no marker because the passage that
  carries them (printed page 14) is missing from the text.
- **Not covered:** the check started from digit groups, so a marker transcribed as some other
  character would not have been found. The two `I`/`1` errors are left because every change is a deletion.

### Footnote markers removed from the Kojiki (2026-12-17)

`japanese/kojiki/english_chamberlain_1919.txt`: 2,237 in-text footnote markers removed on 552 lines,
each with the space before it except one (line 2732), where that space separates two words. 47 of
them were written with a letter (`1a`, `2b`); the letter went with the digits. Nothing else changed.
The index now counts 4,865 lines, not 4,864: the file has no final newline and its line count is
unchanged, so this is a change of counting.

Checked against a scan of the Asiatic Society of Japan's *Transactions*, vol. X, Supplement, in its
February 1906 Tokyo reprint
([in.ernet.dli.2015.70896](https://archive.org/details/in.ernet.dli.2015.70896), PDF SHA-1
`c908b7e503913ac60416127315749a4709cc514c`). Digit groups were paired
with the `page:note` labels and read on a crop or page image of the scan. Where the two disagreed, the
image decided. The scan's printed pages 260-261 are missing, as in a second copy
(`in.gov.ignca.26016`, PDF SHA-1 `e8644876aba60465ebb2a936ff4a3c4bde9db0c5`).

- **Kept:** 321 bracketed margin page numbers (`[n]`) and 3 unbracketed ones (lines 3418, 4201,
  4751); 116 section and note numbers in the appendix; 12 `p. An` labels; 52 dates, quantities, page
  and note references in the introduction; 8 inline `p. N` page labels in the text; 8 figures in the closing
  chronology; 1 in an editorial remark (line 4569); and the `1` of `1-toramu`, where print has `I`.
  Digits in the file header, note labels and note text were not candidates.
- **Unverified, left in place:** 11 markers on the missing pages (line 2375, `1` to `8`; line 2387,
  `1` to `3`); and two whose place in the scan was not found (line 3407, `1`; line 4245, `14`).
- **No superscript visible on the scan page, left in place:** 12 digits, at lines 639 (`6`), 1219
  (`30`), 1780 (`29`), 2161 (`9`), 2187 (`32`), 2423 (`3`, only a faint speck), 2639 (`7`), 2944
  (`19`), 2991 (`6`), 3174 (`6`), 3274 (`14`) and 3751 (`3`).
- **Markers and notes:** 2,217 removed markers match a note label one-to-one. The other 20 are a
  number printed twice for one note, a note that is missing from the text, or a digit that differs
  from its label. 207 labels have no removed marker: 11 are the unverified markers on the missing
  pages (`260:1`-`260:8`, `261:1`-`261:3`); 14 correspond to the other digits left in place above
  (`44:6`, `131:30`, `197:29`, `234:9`, `239:32`, `265:3`, `289:7`, `324:19`, `329:6`, `350:6`,
  `362:14`, `374:1`, `420:3`, `A12:14`); and 182 have no candidate among the body digits.
- **Heading marker, left in place:** line 363, `=== PREFACE. 2 ===` (note `1:2`). Headings were not
  edited.
- **Transcription gaps, not fixed:** passages of the print are missing from this file. 163 of those
  182 labels are in eight runs that belong to such passages: `21:3`-`21:6` and the runs starting at
  `22:1`, `28:1`, `50:1`, `107:1`, `130:14`, `205:1` and `333:1`. For example, the text from
  "Hereupon the two Deities took counsel" through "When they had finished giving birth to countries"
  (Section V) is absent. The other 19 labels are scattered and were not checked one by one.
- **Not covered:** the check started from digit groups, so a marker transcribed as some other
  character would not have been found.

**The check used a different printing from the one transcribed.** The file transcribes the May 1919
reprint; the scan is the February 1906 reprint. No May 1919 scan or title page was found, and nothing
that says it was printed from the same plates as 1906. Indirect evidence that the two agree:

- The 1906 reprint introduced a new pagination: the index added to it gives pages "in the present new
  edition" beside those of "the old editions previous to 1906" (scan of that index, PDF page 574:
  [transactionsasi27japagoog](https://archive.org/details/transactionsasi27japagoog), PDF SHA-1
  `cb0a63ee9a73d2904bc788d1a27cbd9101e5ca2c`).
- The file's `p. N` labels, which mark where the 1919 pages began, follow that pagination. All 104 that
  fall inside a line of the file and could be tested are at the same word in the 1906 scan. Labels at
  the start of a line are not part of that figure: 96 of 222 passed an automated text match and the
  rest were not read.
- The Society's Council report for 1919 calls the 1919 printing "a second reprint of the Supplement to
  Vol. X, the Kojiki" (*Transactions* vol. XLVIII;
  [in.ernet.dli.2015.70948](https://archive.org/details/in.ernet.dli.2015.70948), PDF SHA-1
  `9058a67a3a0b79da26b7aebd1efe45ef07c7f29a`). It does not say how it was printed.

Page breaks say nothing about line breaks or about corrections within a page.

### Passages restored to the Kojiki (2026-12-18, #80)

`japanese/kojiki/english_chamberlain_1919.txt`: 10 lines (8 runs) inserted at the
holes found in #79; no existing line changed. The index now counts 4,875 lines.

Transcribed from the Asiatic Society of Japan *Transactions* vol. X, Supplement, February 1906 reprint
([in.ernet.dli.2015.70896](https://archive.org/details/in.ernet.dli.2015.70896), PDF SHA-1
`c908b7e503913ac60416127315749a4709cc514c`, checked on download). Each restored page was OCR'd at
300 dpi, then every line was read against the page image (cropped and enlarged where doubtful);
footnote markers were left out, as in #79. A word-level comparison with the OCR was used only to catch
slips; every difference was an OCR error. Layout follows the file: one line per printed page,
paragraph and page breaks start a new line, margin line numbers are kept as `[n]`, small-type
asides stay in the sentence, row-end hyphens are closed up. Where a margin number falls inside a word
or compound split across two rows, `[n]` is put after the completed word. Headings (Sects. IV, VI,
VII, XI, XII, XXIX, LXII, CXIX, "VOL. III.") are not in the file and were not added; margin numbers
printed on a heading row (`88`, `267`) are likewise not added.

| Run | Printed pages | Scan PDF pages | Lines | Inserted after line (on main) |
|---|---|---|---|---|
| 1 `21:3`-`21:6` | 21 | 432 | 1 | 476 |
| 2 `22:1`-`23:35` | 22-23 | 433-434 | 2 | 488 |
| 3 `28:1`-`29:26` | 28-29 | 439-440 | 2 | 527 |
| 4 `50:1`-`50:4` | 50 | 461 | 1 | 672 |
| 5 `107:1`-`107:32` | 107 | 518 | 1 | 1062 |
| 6 `130:14`-`131:29` | 130 | 541 | 1 | 1218 |
| 7 `205:1`-`205:28` | 205 | 616 | 1 | 1880 |
| 8 `333:1`-`333:17` | 333 | 742 | 1 | 3023 |

Printed pp. 24-27 and 30-31 carry notes only, as the scan shows (pp. 22-23 have the restored Sect. V
text; Sect. VII starts on p. 32). Printed pages 260-261 are missing from both scans and remain a gap.
Printed as in the scan and kept: `the began afresh` (p. 28), `Earthly Dark-Door`,
`Heavenly-Elder of the-Passes`, `Heavenly-Rock-Door Opener`, `Great Furnace-Princess`, `Futa go`,
`Oho-sazaki`/`Oho-sakaki` (p. 333), no full stop after `Princess-of-Autumn)`, `Great-Food`,
`Great-Vale-Princess` and `(Five Kings and one Queen)`, and the small-type `Possessess.)` on p. 28
(the second small-type line after the Foam-Calm list; read in the clearer second scan, in.gov.ignca.26016; the
first scan's blurred print is consistent with it; not normalized to `Possessor.)`). `(Two Deities.)` on p. 333 has its stop
inside the parenthesis. Macrons and accents over `Oho-bibi` and `Oho-mata` (p. 205) are not carried, as
elsewhere in the translation body. Lower-confidence readings: `Foam-Prince` (p. 28, confirmed in the
second scan) and the small-type stops on p. 333. The 1906 and 1919 printings may differ; only the
scans were checked. Not touched: the stray `30` at line 1219. The `[92]` missing from the paragraph beginning "In the above paragraph the children of the Great-Harvest-Deity" (printed p. 107, line 1 of the scan's row break) was added under #82, after `Harvest-Deity,`.

### Texts added for #58 (checked 2026-12-13)

Each is the Project Gutenberg download with its header and licence included; Git stores it with LF
line endings. None carries Project Gutenberg's "copyrighted eBook" notice. The public-domain basis is publication before
1931, which applies to the United States only.

| File | Project Gutenberg eBook | First publication relied on |
|---|---|---|
| `classical/odyssey/english_pope_1726.txt` | #3160, tr. Alexander Pope | 1725-1726 |
| `classical/aeneid/english_conington_prose_1910.txt` | #73488, tr. John Conington, ed. Edgar S. Shumway | this edition, 1910 |
| `medieval/divine-comedy/english_longfellow_purgatorio.txt` | #1002, tr. H. W. Longfellow | 1867 |
| `medieval/divine-comedy/english_longfellow_paradiso.txt` | #1003, tr. H. W. Longfellow | 1867 |
| `modern/the-trial/german_original.txt` | #69327, Franz Kafka, *Der Prozess* | 1925 |

### eBible.org Old Testament extracts (checked 2026-12-13)

eBible.org's page for each translation, and its `translations.csv`, state "public domain". Each
file holds the 39 Old Testament books of the publisher's verse-per-line download
(`https://ebible.org/Scriptures/<id>_vpl.zip`), one `BOOK chapter:verse text` line per verse, in
that download's book order (not the order of the Tanakh). The New Testament lines are left out,
the byte-order mark and trailing spaces are removed, and lines end with LF. The verse wording is
unchanged. `corpus_index.yaml` records each file's SHA-256, which CI checks.

| File | eBible.org id | SHA-256 of the archive read |
|---|---|---|
| `hebrew/tanakh/english_asv_1901.txt` | `eng-asv` | `7102251c55f754e4799c5803bce501b0877e632508e0ac684822e5800ca1f7be` |
| `hebrew/tanakh/english_darby_1890.txt` | `engDBY` | `ff79f8808bb31a592a9dbb6655e86b646944024addd91970f2641059b1cdea2a` |
| `hebrew/tanakh/english_ylt_1898.txt` | `engylt` | `74dab46e77dfb94163bc500ded20d17b8c5eeb9c06c36822bfdd244de7f6a23c` |

### Public-domain translations added 2026-12-16

Both files below are US public-domain translations first published before 1931; `corpus_index.yaml`
records each output file's SHA-256 and line count, which CI verifies.

- **`classical/gilgamesh/english_thompson_1928.txt`**: R. Campbell Thompson, *The Epic of
  Gilgamish: A New Translation from a Collation of the Cuneiform Tablets in the British Museum
  Rendered Literally into English Hexameters* (London: Luzac & Co., 1928; US public domain as
  published before 1931). Extracted from Internet Sacred Text Archive
  (<https://archive.sacred-texts.com/ane/eog/index.htm>, Tablets I–XII, `eog03.htm`–`eog14.htm`).
  Changes made here: HTML navigation chrome, green page-number markers, marginal line-number spans,
  footnote anchor markers/sections, and the printer's colophon removed; UTF-8 LF endings.
  Transcription corrections on printed pp. 23 and 56 were checked against the
  [1928 scan](https://archive.org/details/thompson-1928-gilgamesh) (Internet Archive PDF
  SHA-1 `131105965b6149ab686e6b0c2b33bc7483212c4a`). The comparison restored a capital
  letter and the printed gap and question-mark punctuation, leaving the superscript
  footnote marker out. Source HTML page SHA-256 digests read:
  - `eog03.htm` `f6710d40ace6f8a7d721ef08d0e958c95c2a73b07355f915fbb0f00075f8d657`
  - `eog04.htm` `94b44b94392fa31bcbdd8dbae1c8199ade0f27de76650e8c635ec78a317a25d4`
  - `eog05.htm` `6e3762774068c7ed0e16946bb879a1095e04d8f83696ffaa0f31de7eebe9515a`
  - `eog06.htm` `006fde16c225f677fdbb781a0e73bdeef4e536242526ea3340afa77931428879`
  - `eog07.htm` `5f020cce5773d7e37f15cdcd762d99334bad1956504e6e4a0243f839ff77492e`
  - `eog08.htm` `196ede80afdd0f6662294af34eba50bb119bb41d42f2c2c0a6a3c7ecfd7347e4`
  - `eog09.htm` `b6a10e7c612fe114613771f2a5544ffc49973ddcc0f24fca217b9ce8303f0d31`
  - `eog10.htm` `5d8abf7066cbdd4ed968cafe872f1396701643df06345f0058a74293a59f3524`
  - `eog11.htm` `135c3f128abbe5cac536d5b96ddc4feaf3251c21a9c3d4e00828cccfc4dfe8b0`
  - `eog12.htm` `edb52cbc033b2f632d9d46bf012b3baacd6a3a832d8927b011705224bf18bb89`
  - `eog13.htm` `ee669e59e7a806efc235707ccd91a93078d69435e0468b96a135ed3458c0bcdd`
  - `eog14.htm` `54e8d01327aed05525a7253a6807c5b7ddaa336aa0a8c8352fa2d3ff58a3df85`
- **`medieval/song-of-roland/english_ohagan_1880.txt`**: John O'Hagan, *The Song of Roland*
  (first published London: C. Kegan Paul & Co., 1880; reprinted in *The Harvard Classics*, Vol. 49,
  *Epic and Saga*, ed. Charles W. Eliot, New York: P. F. Collier & Son, 1910; US public domain as
  published before 1931). Extracted from Project Gutenberg eBook #14019 (`pg14019.txt`, SHA-256
  `6536d90a32107271660956a499ea852eed2c386ac05f8b64aaf94ea2b79ea842`, which carries no "copyrighted
  eBook" notice). Changes made here: extracted *The Song of Roland* only (excluding *The Destruction
  of Dá Derga's Hostel* and the 1910 volume introductory note), removed the Project Gutenberg header
  and footer as required for extracts, normalized CRLF to LF and trimmed trailing spaces; verse
  wording unchanged.
- **Deferred (copyright not verified US public domain):** Yevgeny Zamyatin's Russian *We* (*Мы*)
  was not added. Its first complete Russian edition appeared in New York in 1952 (Chekhov Publishing
  House); without a verified US Copyright Office non-renewal / URAA clearance, it stays out under
  `AGENTS.md`.

## 2. Files under their own terms

### OpenScriptures Hebrew Bible (morphhb): `hebrew/tanakh/hebrew_masoretic.txt`

- Source: Open Scriptures Hebrew Bible (OSHB), <https://github.com/openscriptures/morphhb>,
  based on the Westminster Leningrad Codex (WLC 4.20).
- Terms, as published in the morphhb `README.md` and `LICENSE.md`: the text of the WLC is in the
  public domain; the OSHB lemma and morphology data are licensed under
  [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).
- Attribution requested by OSHB: "Original work of the Open Scriptures Hebrew Bible available at
  https://github.com/openscriptures/morphhb".
- This file contains the pointed Hebrew text only. It is credited to OSHB as requested.

### Tanzil Quran Text: `arabic-persian/quran/arabic_original.txt`

- Source: Tanzil Project, <https://tanzil.net>. Tanzil Quran Text (Uthmani, Version 1.1),
  Copyright (C) 2007-2026 Tanzil Project.
- Licence: Creative Commons Attribution 3.0, with the Tanzil terms of use published at
  <https://tanzil.net/docs/text_license>:
  - Permission is granted to copy and distribute verbatim copies of this text, but changing it is
    not allowed.
  - The source (Tanzil Project) must be clearly indicated, with a link to tanzil.net so users can
    track changes.
  - The copyright notice must be included in all verbatim copies, and reproduced appropriately in
    all files derived from or containing a substantial portion of the text.
- The Tanzil copyright block is kept, unmodified, at the end of the file. **Do not edit,
  normalise, reflow or re-encode this file.** Analysis outputs that reproduce a substantial portion
  of it must carry the Tanzil notice.

### Tanzil translations: `arabic-persian/quran/english_pickthall_1930.txt`, `english_yusufali_1934.txt`

- Source: Tanzil translations page, <https://tanzil.net/trans/>.
- Tanzil's published terms for these files: "The translations provided at this page are for
  non-commercial purposes only. If used otherwise, you need to obtain necessary permission from
  the translator or the publisher."
- Underlying copyright status (not verified): Pickthall's translation was first published in 1930.
  Yusuf Ali's was first published in 1934; its US status is uncertain.

### GRETIL Sanskrit e-texts: `sanskrit/bhagavad-gita/sanskrit_original.txt`, `sanskrit/rigveda/sanskrit_original.txt`

- Publisher: Göttingen Register of Electronic Texts in Indian Languages (GRETIL), SUB Göttingen,
  <https://gretil.sub.uni-goettingen.de/>.
- Sources (TEI originals):
  - Bhagavadgītā with the commentary ascribed to Śaṃkara:
    <https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_bhagavadgItA-comm.xml>
    (data entry and contribution: Gaudiya Grantha Mandira)
  - Ṛgveda-Saṃhitā, Aufrecht edition (Bonn 1877):
    <https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_Rgveda-edAufrecht.xml>
    (data entry: Barend A. Van Nooten and Gary B. Holland; contribution: Detlef Eichler)
- Licence, as stated in the `<availability>` block of each TEI source file and in the header of
  each corpus file: "Distributed under a Creative Commons Attribution-NonCommercial-ShareAlike 4.0
  International License" (<https://creativecommons.org/licenses/by-nc-sa/4.0/>). GRETIL adds: "This
  e-text was provided to GRETIL in good faith that no copyright rights have been infringed. If
  anyone wishes to assert copyright over this file, please contact the GRETIL management ... The
  file will be immediately removed pending resolution of the claim."
- These two files may be used for **non-commercial** purposes only, adaptations must be shared
  under the same licence, and the GRETIL header must be kept. These terms are not compatible with
  MIT; the repository's MIT licence does not apply to them.

### Perseus Digital Library: `classical/metamorphoses/latin_original.txt`

- Source: Perseus Digital Library, Tufts University, `canonical-latinLit`,
  [`phi0959.phi006.perseus-lat2.xml` at `669d365`](https://github.com/PerseusDL/canonical-latinLit/blob/669d3657637ee44fb0aed2c37dd0f95c2b062193/data/phi0959/phi006/phi0959.phi006.perseus-lat2.xml):
  Ovid, *Metamorphoses*, ed. Hugo Magnus (Gotha: F.A. Perthes, 1892). SHA-256 of the XML read:
  `8719b7d375018d4f519561287badb7bc55de57341c136e6ff4c3141bad45d407`.
- Licence: [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/),
  as published in that repository's `license.md` (the XML header carries no availability statement
  of its own). This extract is shared under the same licence.
- Changes made here: one `book line text` row per verse of the main text, XML markup removed, runs
  of whitespace collapsed, LF line endings. The verse wording is unchanged. The editor's notes are
  left out, including the variant and rejected verses printed inside them, so line numbers skip
  where Magnus keeps a verse out of the text (for example 8.596 is followed by 8.601).

### Russian Wikisource: `romantic/eugene-onegin/russian_original.txt`

- Source: the text of A. S. Pushkin, *Полное собрание сочинений в 10 томах*, 4th edition
  (Leningrad: Nauka, 1977–79), as transcribed on Russian Wikisource, read at these revisions:
  - [Посвящение](https://ru.wikisource.org/w/index.php?oldid=4582194) (revision 4582194)
  - [Глава 1](https://ru.wikisource.org/w/index.php?oldid=5059920) (revision 5059920)
  - [Глава 2](https://ru.wikisource.org/w/index.php?oldid=5692132) (revision 5692132)
  - [Глава 3](https://ru.wikisource.org/w/index.php?oldid=5741784) (revision 5741784)
  - [Глава 4](https://ru.wikisource.org/w/index.php?oldid=5745332) (revision 5745332)
  - [Глава 5](https://ru.wikisource.org/w/index.php?oldid=5745333) (revision 5745333)
  - [Глава 6](https://ru.wikisource.org/w/index.php?oldid=5058205) (revision 5058205)
  - [Глава 7](https://ru.wikisource.org/w/index.php?oldid=5058206) (revision 5058206)
  - [Глава 8](https://ru.wikisource.org/w/index.php?oldid=5790735) (revision 5790735)
- Licence: the work was first published complete in 1833 and is in the public domain (the chapter
  pages mark it `PD-old`). Wikisource's contributions are offered under
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); this file is shared under the same
  licence.
- Contents: the dedication and chapters one to eight. Left out: Pushkin's notes, the fragments of
  Onegin's journey, the tenth-chapter fragments, and the footnotes and variant readings on the pages.
- Changes made here: wiki markup, templates, images and footnotes removed; stanza numbers written as
  plain Roman numerals; visual indents written as four spaces. The dotted rows that stand for omitted
  lines are kept; spaces that a footnote marker stood in for are restored, runs of spaces are
  collapsed, and one Cyrillic letter inside the French name "Staël" is replaced by the Latin one.
  The verse wording is unchanged.

### English Wikisource: `sanskrit/rigveda/english_griffith_1896_books2-10.txt`

- Source: Ralph T.H. Griffith, *The Hymns of the Rigveda* (1896), as transcribed on English
  Wikisource under
  [The Hymns of the Rigveda](https://en.wikisource.org/wiki/The_Hymns_of_the_Rigveda), 837 hymns.
  Book 1 stays in `english_griffith_1896_book1.txt` (sacred-texts.com).
- Licence: the translation is in the public domain (the work page marks it `PD-old`). Wikisource's
  contributions are offered under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/);
  this file is shared under the same licence.
- Changes made here: wiki markup, errata links and scan footnotes removed; HTML entities decoded; one
  marked misprint corrected as the page marks it; hymn headings added. Hymns 4.27 and 5.1 are
  transcluded on Wikisource, so their verses come from scan pages (DjVu pages [448](https://en.wikisource.org/w/index.php?oldid=14389889), [484](https://en.wikisource.org/w/index.php?oldid=14823728), [485](https://en.wikisource.org/w/index.php?oldid=14823743)).
  Hymn 10.34 is read at its first 2005 revision, because later revisions rewrite Griffith's wording.
- Later edits: each hymn was compared with its first (2005) revision. Proofreading corrections are
  kept. Changes that altered Griffith's text are undone here: 10.86.13-14 (replaced by unrelated text
  on Wikisource), glosses inserted in 10.97, "four-cornered" in 10.58, and American respellings of
  "defence", "skilful" and "woollen". This comparison cannot find an error present since 2005.
- Numbering: Griffith prints the eleven Valakhilya hymns (standard 8.49-8.59) after 8.92, as
  8.93-8.103, so his 8.49-8.92 are standard 8.60-8.103.
- Known gaps, checked verse by verse against the GRETIL Sanskrit numbering. Griffith put 10.61.5-9
  and 10.86.16-17 in a Latin appendix, which is not included. The transcription lacks or misprints a
  verse number at 5.44.14, 5.55.8, 8.82.29, 9.7.9, 10.48.7 and 10.132.5; it is left as transcribed.
- Page revisions (hymn@revision; open with `https://en.wikisource.org/w/index.php?oldid=<revision>`):

  - Book 2: 1@14397117, 2@14397128, 3@14397140, 4@14397152, 5@14397158, 6@14397159, 7@14397160, 8@14397161, 9@14397162, 10@14397118, 11@14397119, 12@14397120, 13@14397121, 14@15681811, 15@14397123, 16@14397124, 17@14397125, 18@14397126, 19@14397127, 20@14397129, 21@14397130, 22@14397131, 23@14397132, 24@14397133, 25@14397134, 26@14397135, 27@14397136, 28@14397137, 29@14397138, 30@14397141, 31@14397142, 32@14397143, 33@14397144, 34@14397145, 35@14397146, 36@14397148, 37@14397149, 38@14397150, 39@14397151, 40@14397153, 41@14504593, 42@14397155, 43@14397156
  - Book 3: 1@14397163, 2@15397296, 3@14397187, 4@14397199, 5@14397211, 6@14397223, 7@14397227, 8@14397228, 9@14397229, 10@14397164, 11@14397165, 12@14397166, 13@14397167, 14@14397168, 15@14397169, 16@14397170, 17@14397171, 18@14397172, 19@14397173, 20@14397175, 21@14397176, 22@14397177, 23@14397178, 24@14397179, 25@14397180, 26@14397182, 27@14397183, 28@14397185, 29@14397186, 30@14397188, 31@14397189, 32@14397190, 33@14397192, 34@14397193, 35@14397194, 36@14397195, 37@14397196, 38@14397197, 39@14397198, 40@14397200, 41@14397201, 42@14397202, 43@14397203, 44@14397204, 45@14397205, 46@14397206, 47@14397207, 48@14397209, 49@14397210, 50@14397212, 51@14397213, 52@14397214, 53@14397215, 54@14397216, 55@14397217, 56@14397219, 57@14397220, 58@14397221, 59@14397222, 60@14397224, 61@14397225, 62@14397226
  - Book 4: 1@14397230, 2@14397243, 3@14397254, 4@14397266, 5@14397278, 6@14397290, 7@14397291, 8@14397292, 9@14397293, 10@14397232, 11@14397233, 12@14397234, 13@14397235, 14@14397236, 15@14397237, 16@14397238, 17@14397239, 18@14397240, 19@14397241, 20@14397244, 21@14397245, 22@14397246, 23@14397247, 24@14397248, 25@14397250, 26@14397251, 27@14396163, 28@14397252, 29@14397253, 30@14397255, 31@14397256, 32@14397257, 33@14397258, 34@14397259, 35@14397260, 36@14397261, 37@14397262, 38@14397263, 39@14397265, 40@14397267, 41@14397268, 42@14397269, 43@14397270, 44@14397272, 45@14888200, 46@14397274, 47@14397275, 48@14397276, 49@14397277, 50@14397279, 51@14397280, 52@14397282, 53@14397283, 54@14397284, 55@14397285, 56@14397286, 57@14397288, 58@14397289
  - Book 5: 1@14823744, 2@14397306, 3@14397317, 4@14397329, 5@14397340, 6@14397351, 7@14397362, 8@14397373, 9@14397383, 10@14397296, 11@14397297, 12@14397298, 13@14397299, 14@14397300, 15@14397301, 16@14397302, 17@14397303, 18@14397304, 19@14397305, 20@14397307, 21@14397308, 22@14397309, 23@14397310, 24@14397311, 25@14397312, 26@14397313, 27@14397314, 28@14397315, 29@14397316, 30@14397318, 31@14397319, 32@14397320, 33@14397321, 34@14397322, 35@14397323, 36@14397324, 37@14397325, 38@14397326, 39@14397328, 40@14397330, 41@14397331, 42@14397332, 43@14397333, 44@14397334, 45@14397335, 46@14397336, 47@14397337, 48@14397338, 49@14397339, 50@14397341, 51@14397342, 52@14397343, 53@14397344, 54@14397345, 55@14397346, 56@14397347, 57@14397348, 58@14397349, 59@14397350, 60@14397352, 61@14397353, 62@14397354, 63@14397355, 64@14397356, 65@14397357, 66@14397358, 67@14397359, 68@14397360, 69@14397361, 70@14397363, 71@14397364, 72@14397365, 73@14397366, 74@14397367, 75@14397368, 76@14397369, 77@14397370, 78@14397371, 79@14397372, 80@14397374, 81@14397375, 82@14397376, 83@14397377, 84@14397378, 85@14397379, 86@14397380, 87@14397381
  - Book 6: 1@14397384, 2@14397395, 3@14397406, 4@14397418, 5@14397429, 6@14397440, 7@14397451, 8@14397458, 9@14397459, 10@14397385, 11@14397386, 12@14397387, 13@14397388, 14@14397389, 15@14397390, 16@14397391, 17@14397392, 18@14397393, 19@14397394, 20@14397396, 21@14397397, 22@14397398, 23@14397399, 24@14397400, 25@14397401, 26@14397402, 27@14397403, 28@14397404, 29@14397405, 30@14397408, 31@14397409, 32@14397410, 33@14397411, 34@14397412, 35@14397413, 36@14397414, 37@14397415, 38@14397416, 39@14397417, 40@14397419, 41@14397420, 42@14397421, 43@14397422, 44@14397423, 45@14397424, 46@14397425, 47@14397426, 48@14397427, 49@14397428, 50@14397430, 51@14397431, 52@14397432, 53@14397433, 54@14397434, 55@14397435, 56@14397436, 57@14397437, 58@14397438, 59@14397439, 60@14397441, 61@14397442, 62@14397443, 63@14397444, 64@14397445, 65@14397446, 66@14397447, 67@14397448, 68@14397449, 69@14397450, 70@14397452, 71@14397453, 72@14397454, 73@14397455, 74@14397456, 75@14397457
  - Book 7: 1@14397460, 2@14397477, 3@14397488, 4@14397500, 5@14397512, 6@14397524, 7@14397535, 8@14397546, 9@14397558, 10@14397461, 11@14397468, 12@14397469, 13@14397470, 14@14397471, 15@14397472, 16@14397473, 17@14397474, 18@14397475, 19@14397476, 20@14397478, 21@14397479, 22@14397480, 23@14397481, 24@14397482, 25@14397483, 26@14397484, 27@14397485, 28@14397486, 29@14397487, 30@14397489, 31@14397490, 32@14397492, 33@14397493, 34@14397494, 35@14397495, 36@14397496, 37@14397497, 38@14397498, 39@14397499, 40@14397501, 41@14397503, 42@14397504, 43@14397505, 44@14397506, 45@14397507, 46@14397508, 47@14397509, 48@14397510, 49@14397511, 50@14397513, 51@14397514, 52@14397515, 53@14397516, 54@14397517, 55@14397518, 56@14397519, 57@14397521, 58@14397522, 59@14397523, 60@14397525, 61@14397526, 62@14397527, 63@14397528, 64@14397529, 65@14397530, 66@14397531, 67@14397532, 68@14397533, 69@14397534, 70@14397536, 71@14397537, 72@14397538, 73@14397539, 74@14397540, 75@14397541, 76@14397542, 77@14397543, 78@14397544, 79@14397545, 80@14397547, 81@14397548, 82@14397549, 83@14397550, 84@14397551, 85@14397552, 86@14397553, 87@14397554, 88@14397555, 89@14397557, 90@14397559, 91@14397560, 92@14397561, 93@14397562, 94@14397563, 95@14397564, 96@14397565, 97@14397566, 98@14397567, 99@14397568, 100@14397462, 101@14397464, 102@14397465, 103@14397466, 104@14397467
  - Book 8: 1@14397569, 2@14397585, 3@14397597, 4@14397608, 5@14397620, 6@14526331, 7@14397645, 8@14397656, 9@14397667, 10@14397570, 11@14397575, 12@14397576, 13@14397578, 14@14397579, 15@14397580, 16@14397581, 17@15865877, 18@14397583, 19@14397584, 20@14397586, 21@14397587, 22@14397588, 23@14397589, 24@14397590, 25@14397591, 26@14397592, 27@14397593, 28@14397594, 29@14397595, 30@14397598, 31@14397599, 32@14397600, 33@14397601, 34@14397602, 35@14397603, 36@14397604, 37@14397605, 38@14397606, 39@14397607, 40@14397609, 41@14397610, 42@14397611, 43@14397612, 44@14397613, 45@14397614, 46@14913340, 47@14397617, 48@14397618, 49@14397619, 50@14397622, 51@14397623, 52@14397624, 53@14397626, 54@14397627, 55@14397628, 56@14397629, 57@14397631, 58@16182721, 59@14397633, 60@14397635, 61@14397636, 62@14397637, 63@14397638, 64@14397639, 65@14397640, 66@14397641, 67@14397642, 68@14397643, 69@14397644, 70@14397646, 71@14397647, 72@14397648, 73@14397649, 74@14397650, 75@14397651, 76@14397652, 77@14397653, 78@14397654, 79@14397655, 80@14397657, 81@14397658, 82@14631067, 83@14397660, 84@14397661, 85@14397662, 86@14397663, 87@14397664, 88@14397665, 89@14397666, 90@14397668, 91@14397669, 92@14397670, 93@14397671, 94@14397672, 95@14397673, 96@14397674, 97@14397675, 98@14397676, 99@14397677, 100@14397571, 101@14397572, 102@14397573, 103@14397574
  - Book 9: 1@14397678, 2@14397704, 3@14397716, 4@14397728, 5@14397739, 6@14397751, 7@14397762, 8@14397773, 9@14397784, 10@14397679, 11@14397690, 12@14397696, 13@14397697, 14@14397698, 15@14397699, 16@14397700, 17@14397701, 18@14397702, 19@14397703, 20@14397705, 21@14397706, 22@14397707, 23@14397709, 24@14397710, 25@14397711, 26@14397712, 27@14397713, 28@14397714, 29@14397715, 30@14397717, 31@14397718, 32@14397719, 33@14397720, 34@14397721, 35@14397723, 36@14397724, 37@14397725, 38@14397726, 39@14397727, 40@14397729, 41@14397730, 42@14397731, 43@14397732, 44@14397733, 45@14397734, 46@14397735, 47@14397736, 48@14397737, 49@14397738, 50@14397740, 51@14397741, 52@14397743, 53@14397744, 54@14397745, 55@14397746, 56@14397747, 57@14397748, 58@14397749, 59@14397750, 60@14397752, 61@14397753, 62@14397754, 63@14397755, 64@14397756, 65@14397757, 66@14397758, 67@14397759, 68@14397760, 69@14397761, 70@14397763, 71@14397764, 72@14397765, 73@14397766, 74@14397767, 75@14397768, 76@14397769, 77@14397770, 78@14397771, 79@14397772, 80@14397774, 81@14397775, 82@14397776, 83@14397777, 84@14397778, 85@14397779, 86@14397780, 87@14397781, 88@14397782, 89@14397783, 90@14397785, 91@14397786, 92@14397787, 93@14397788, 94@14397789, 95@14397790, 96@14397791, 97@15397295, 98@14397793, 99@14397794, 100@14397680, 101@14397681, 102@14397682, 103@14397683, 104@14397684, 105@14397685, 106@14397686, 107@14397687, 108@14397688, 109@14397689, 110@14397691, 111@14397692, 112@14397693, 113@14397694, 114@14397695
  - Book 10: 1@14396922, 2@14397025, 3@14397037, 4@14397048, 5@14397059, 6@14397071, 7@14397082, 8@14397093, 9@14397106, 10@14396923, 11@14396934, 12@14396945, 13@14396956, 14@14396967, 15@14396978, 16@14396990, 17@14397001, 18@14397012, 19@14397023, 20@14397027, 21@14397028, 22@14397029, 23@14397030, 24@14397031, 25@14397032, 26@14397033, 27@14397034, 28@14397035, 29@14397036, 30@14397038, 31@14397039, 32@14397040, 33@14397041, 34@54741, 35@14397043, 36@14397044, 37@14397045, 38@14397046, 39@14397047, 40@14397049, 41@14397050, 42@14397051, 43@14397052, 44@14397053, 45@14397054, 46@14397055, 47@14397056, 48@14397057, 49@14397058, 50@14397060, 51@14430057, 52@14397062, 53@14397063, 54@14397064, 55@14397065, 56@14397067, 57@14397068, 58@14397069, 59@14397070, 60@14397072, 61@14397073, 62@14397074, 63@14397075, 64@14397076, 65@14397077, 66@14397078, 67@14397079, 68@14397080, 69@14397081, 70@14397083, 71@14397084, 72@14397085, 73@14397086, 74@14397087, 75@14397088, 76@14397089, 77@14397090, 78@14397091, 79@14397092, 80@14397094, 81@14397095, 82@14397096, 83@14397098, 84@14397099, 85@14397100, 86@14397101, 87@14397103, 88@14397104, 89@14397105, 90@14397107, 91@14397108, 92@14397109, 93@14397110, 94@14397111, 95@14397112, 96@14397113, 97@14397114, 98@14397115, 99@14397116, 100@14396924, 101@14396925, 102@14396926, 103@14396927, 104@14396928, 105@14396929, 106@14396930, 107@14396931, 108@14396932, 109@15040191, 110@14396935, 111@14396936, 112@14396937, 113@14396938, 114@14396939, 115@14396940, 116@14396941, 117@14396942, 118@14396943, 119@14396944, 120@14396946, 121@14396947, 122@14396948, 123@14396949, 124@14396950, 125@14396951, 126@14396952, 127@14396953, 128@14396954, 129@14396955, 130@14396957, 131@14396958, 132@14396959, 133@14396960, 134@14396961, 135@14396962, 136@14396963, 137@14396964, 138@14396965, 139@14396966, 140@14396968, 141@14396969, 142@14396970, 143@14396971, 144@14396972, 145@14396973, 146@14396974, 147@14396975, 148@14396976, 149@14396977, 150@14396979, 151@14396980, 152@14396981, 153@14396982, 154@14396983, 155@14396984, 156@14396985, 157@14396986, 158@14396987, 159@14396989, 160@14396991, 161@14396992, 162@14396993, 163@14396994, 164@14396995, 165@14781653, 166@14396997, 167@14396998, 168@14396999, 169@14397000, 170@14397002, 171@14397003, 172@14397004, 173@14397005, 174@14397006, 175@14397007, 176@14397008, 177@14397009, 178@14397010, 179@14397011, 180@14397013, 181@14397014, 182@14397015, 183@14397016, 184@14397017, 185@14397018, 186@14397019, 187@14397020, 188@14397021, 189@14397022, 190@14397024, 191@14395948

## 3. Status not verified

These files are probably redistributable, but their status has not been checked:

| File | Why it is uncertain |
|---|---|
| `japanese/kojiki/japanese_original.txt` | Aozora Bunko annotated edition; the annotator's apparatus may still be protected in some countries |
| `japanese/oku-no-hosomichi/japanese_original.txt` | Aozora Bunko annotated edition; same as above |
| `japanese/tale-of-genji/japanese_original.txt` | Aozora Bunko text of Yosano Akiko's modern-Japanese translation (1938-39), not Murasaki Shikibu's original |
| `japanese/heike-monogatari/japanese_original.txt` | University of Virginia Japanese Text Initiative e-text; terms not checked |
| `classical/iliad/greek_original.txt`, `classical/odyssey/greek_original.txt` | "Sacred Texts Archive"; the specific edition is unknown |
| `chinese-classical/*/chinese_original.txt` | ctext.org and Chinese Wikisource; ancient texts, but ctext.org's terms for bulk extraction not checked |
| `arabic-persian/rubaiyat/persian_original*.txt`, `arabic-persian/shahnameh/persian_original*.txt` | Ganjoor; medieval texts, site terms not checked |

If you are a rights holder and believe a file here should not be redistributed, please open an
issue and it will be removed.
