# API reference

## OcrPlatform
| Method | Description |
|---|---|
| `ingest_text(text, title, source="")` | OCR + persist + index text, returns `OcrResult` |
| `ingest_bytes(data, title, source="")` | Same for text/PGM/PPM bytes |
| `ingest_file(path, title=None)` | Same for a file |
| `ingest_many(items)` | Batch ingest, returns `BatchResult` |
| `get_document(id)` / `list_documents(limit, offset)` / `delete_document(id)` | CRUD |
| `search(query, mode, limit)` / `phrase_search(phrase, limit)` | TF-IDF / phrase search |
| `export(id, format)` | txt/md/html/json/csv/xml |
| `report(id)` / `report_markdown(id)` / `validate(id)` | Quality + validation |
| `stats()` / `batch_report()` | Platform aggregates |

## REST-like route table
`ocr_platform.route_table()` lists the routes an embedding web framework
would expose (`POST /documents`, `GET /search`, ...). No server is bundled;
the facade is the API.

## Errors
All errors derive from `OcrError` with a stable `code` attribute:
`ValidationError`, `ConfigError`, `ImportFormatError`, `ExportError`,
`EngineError`, `PersistenceError`, `NotFoundError`, `PipelineError`, `SearchError`.
