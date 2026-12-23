# OCR Document Platform

<p align="center">
  <img src="assets/logo.svg" alt="OCR Document Platform logo" width="180">
</p>

<p align="center">
  <img alt="Python standard library only" src="https://img.shields.io/badge/Python-stdlib%20only-355c7d">
  <img alt="Storage SQLite" src="https://img.shields.io/badge/Storage-SQLite-0f766e">
  <img alt="Export formats 6" src="https://img.shields.io/badge/Export-6%20formats-6c5b7b">
  <img alt="License MIT" src="https://img.shields.io/badge/License-MIT-c06c84">
</p>

A runnable **Python standard-library-only** OCR document platform:
ingest documents, run them through a recognition pipeline, analyse layout,
detect language, score confidence, post-process text, index it for full-text
search, persist it in SQLite, export it in six formats, and report on quality —
via a CLI or an API-like in-process facade.

> Engine note: with no third-party dependencies allowed, the bundled engines
> are `plain` (text / ink-region extraction), `mock` (deterministic demo), and
> `template` (3x5 glyph template matching). The platform layers are
> engine-agnostic: implement `BaseEngine` to plug in a production OCR engine
> without touching pipeline, layout, search, export, or persistence.

## Features

- **Models** — Document / Page / Block / Line / Word with bounding boxes (IoU, merge, contains)
- **Image preprocessing** — grayscale, Otsu binarization, contrast stretch, median filter, crop, resize, projections, ink ratio
- **Importers** — plain text, PGM (P2/P5), PPM (P3/P6), format detection by magic bytes
- **Pipeline** — recognize → language detection → post-processing → confidence filter → validation
- **Layout** — word→line→block grouping, reading order, column detection, margins, block classification
- **Language** — script detection (Latin/Arabic/Cyrillic/Greek/Hebrew/CJK/Devanagari) + stopword language ID (en/es/fr/de/pt/it)
- **Post-processing** — dehyphenation, common OCR-error fixes, spell correction, entity extraction (emails/URLs/dates/numbers)
- **Confidence** — mean/median/percentiles, quality grades A–F, histograms, calibration, filtering
- **Search** — inverted index, TF-IDF ranking, AND/OR queries, phrase search, snippets
- **Persistence** — SQLite repository (documents + jobs), stats, title search
- **Batch** — batch text/file processing with per-item results and progress callback
- **Export** — TXT, Markdown, HTML, JSON, CSV (word-level), XML
- **Reporting** — per-document and batch quality reports (dict + Markdown)
- **Validation** — structured validation reports for documents/pages/words/boxes/titles
- **CLI + API facade** — `python -m ocr_platform ...` and `OcrPlatform`

## Quick start

```bash
python -m ocr_platform demo
python examples/demo.py
python -m unittest discover -s tests -v
```

```python
from ocr_platform import OcrPlatform

with OcrPlatform(db_path="ocr.db") as platform:
    result = platform.ingest_text("The quick brown fox.\n\nSecond paragraph.", "Animals")
    doc = result.document
    print(doc.document_id, doc.word_count, doc.confidence, doc.language)
    print(platform.search("quick fox"))
    print(platform.export(doc.document_id, "md"))
    print(platform.report_markdown(doc.document_id))
    print(platform.stats())
```

## CLI

```bash
python -m ocr_platform --db ocr.db ingest-text --title Notes --text "hello document world"
python -m ocr_platform --db ocr.db ingest-file scan.pgm --title Scan
python -m ocr_platform --db ocr.db list
python -m ocr_platform --db ocr.db search "document" --mode and
python -m ocr_platform --db ocr.db export <document_id> --format md --out out.md
python -m ocr_platform --db ocr.db report <document_id>
python -m ocr_platform --db ocr.db stats
```

## Project layout

```
ocr_platform/   22 modules: models, config, validation, image_preprocess,
                ocr_engine, layout, language, confidence, postprocess,
                search_index, importers, exporters, persistence,
                pipeline, reporting, batch, api, cli, errors, utils
tests/          unittest suite (50+ tests)
docs/           architecture, usage, api reference
examples/       runnable demo
```

## Documentation

- [Architecture](docs/architecture.md)
- [Usage guide](docs/usage.md)
- [API reference](docs/api.md)

## Author

Ammar Abdel Fattah (عمار عبد الفتاح) — AI Engineer

## License

MIT — see [LICENSE](LICENSE).


---

## 🖼️ Project Snapshot

![OCR Document Platform cover](https://capsule-render.vercel.app/api?type=waving&color=0:355c7d,50:6c5b7b,100:c06c84&height=160&section=header&text=OCR%20Document%20Platform&fontSize=38&fontColor=ffffff&animation=fadeIn)

![OCR Document Platform repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=ocr-document-platform&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)

---

## Visual overview

![OCR Document Platform architecture](assets/architecture.svg)

![OCR recognition pipeline](assets/pipeline.svg)

The diagrams above summarise the layers already described in this README:
import and preprocessing feed an engine-agnostic recognition stage, layout,
language, confidence and post-processing shape the result, and search, SQLite
persistence, six export formats and quality reporting complete the platform.
The project logo lives at [`assets/logo.svg`](assets/logo.svg).
