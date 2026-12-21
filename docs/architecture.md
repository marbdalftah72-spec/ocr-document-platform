# Architecture

## Layers
1. **Domain** (`models`, `errors`, `utils`, `config`, `validation`) — pure data and rules, no I/O.
2. **Recognition** (`image_preprocess`, `importers`, `ocr_engine`) — pixels/bytes in, `Document` out.
3. **Enrichment** (`layout`, `language`, `confidence`, `postprocess`) — structure and quality.
4. **Services** (`pipeline`, `search_index`, `persistence`, `exporters`, `reporting`, `batch`).
5. **Interfaces** (`api.OcrPlatform`, `cli`) — the only entry points callers need.

## Data flow
`bytes/text/image -> importer -> engine -> Document -> pipeline enrichment
(language, postprocess preview, confidence filter, validation) -> repository
(SQLite JSON payload + indexed columns) + inverted index -> search/export/report`

## Design decisions
- Stdlib only: SQLite for persistence, `argparse` for CLI, Netpbm for images.
- Documents serialize to a single JSON payload; hot columns (title, counts,
  confidence) are denormalized for listing/stats without parsing payloads.
- Engines implement `BaseEngine.recognize_text/recognize_image`; swapping in a
  production engine does not change any other layer.
- Confidence is carried per word and aggregated upward (line/block/page/document).
