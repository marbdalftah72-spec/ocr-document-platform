"""Exception hierarchy for the OCR platform."""
class OcrError(Exception):
    """Base error."""
    code="ocr_error"
class ValidationError(OcrError):
    code="validation_error"
class ConfigError(OcrError):
    code="config_error"
class ImportFormatError(OcrError):
    code="import_format_error"
class ExportError(OcrError):
    code="export_error"
class EngineError(OcrError):
    code="engine_error"
class PersistenceError(OcrError):
    code="persistence_error"
class NotFoundError(OcrError):
    code="not_found"
class PipelineError(OcrError):
    code="pipeline_error"
class SearchError(OcrError):
    code="search_error"
