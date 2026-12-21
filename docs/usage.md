# Usage guide

## Ingest
- Text: `platform.ingest_text(text, title)` — form-feed (`\f`) separates pages, blank lines separate blocks.
- Bytes: `platform.ingest_bytes(data, title)` — auto-detects text / PGM / PPM.
- File: `platform.ingest_file(path)` — title defaults to the file stem.
- Batch: `platform.ingest_many([("Title", "text"), ...])` returns a `BatchResult`.

## Configure
```python
from ocr_platform import OcrPlatform, OcrConfig
platform = OcrPlatform(config=OcrConfig(language="en", min_confidence=0.5, dpi=300, spell_correct=True))
```

## Search & export
`search(query, mode="and"|"or")`, `phrase_search(phrase)`,
`export(document_id, "txt"|"md"|"html"|"json"|"csv"|"xml")`.

## Quality
`report(document_id)` / `report_markdown(document_id)` give grade, confidence
distribution, low-confidence count, top words and per-page quality.
