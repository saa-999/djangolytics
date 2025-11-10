MAX_FILE_SIZE_BYTES = 7 * 1024 * 1024
ALLOWED_CONTENT_TYPES = {
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/vnd.ms-excel",
    "application/vnd.ms-excel.sheet.macroEnabled.12",
    "application/vnd.ms-excel.sheet.binary.macroEnabled.12",
}
FALLBACK_CONTENT_TYPES = {"application/octet-stream", ""}
PREVIEW_MAX_ROWS = 100
PREVIEW_MAX_COLS = 40
CACHE_TTL_SECONDS = 180
