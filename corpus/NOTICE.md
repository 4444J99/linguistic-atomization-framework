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

### Project Gutenberg copyrighted eBook: `modern/the-trial/english_wyllie_pg7849.txt`

- This is **David Wyllie's** English translation of Kafka's *The Trial* (Project Gutenberg eBook
  #7849). It was previously mislabelled in this repository as the 1937 Willa and Edwin Muir
  translation.
- Project Gutenberg lists it as "Copyrighted". The translation is distributed by Project Gutenberg
  with the copyright holder's permission under the Project Gutenberg License. The file keeps the
  full Project Gutenberg header, the translator's copyright notice and the Project Gutenberg
  licence; **do not strip them**.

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
