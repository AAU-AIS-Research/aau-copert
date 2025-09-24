from greenroad.core.model import ExportFormats

MIME_MAP = {
    ExportFormats.CSV: "text/csv",
    ExportFormats.PARQUET: "application/octet-stream",
}
