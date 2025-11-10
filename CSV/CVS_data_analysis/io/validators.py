import os, re, csv
from ..core.constants import MAX_FILE_SIZE_BYTES, ALLOWED_CONTENT_TYPES, FALLBACK_CONTENT_TYPES

class FileValidator:
    @staticmethod
    def _safe_filename(name):
        name = os.path.basename(name or "").strip()
        if "\x00" in name:
            return ""
        if not name.lower().endswith(".csv"):
            return ""
        base, ext = os.path.splitext(name)
        base = re.sub(r"[^\w\.\-\s]", "_", base, flags=re.UNICODE)
        base = re.sub(r"\s+", "_", base).strip("_")
        base = base.replace(".", "_")
        if not base:
            base = "data"
        return (base[:80] + ext.lower())

    @staticmethod
    def _sniff_text(first_bytes):
        if b"\x00" in first_bytes:
            return False
        try:
            first_bytes.decode("utf-8", errors="replace")
            return True
        except Exception:
            return False

    @staticmethod
    def validate_uploaded_file(django_file):
        if not django_file:
            raise ValueError("No file provided.")
        if django_file.size > MAX_FILE_SIZE_BYTES:
            raise ValueError("File too large (max 5MB).")
        ct = getattr(django_file, "content_type", "") or ""
        ext_ok = str(getattr(django_file, "name", "")).lower().endswith(".csv")
        if ct not in ALLOWED_CONTENT_TYPES and not (ct in FALLBACK_CONTENT_TYPES and ext_ok):
            raise ValueError(f"Unsupported content type: {ct or 'unknown'}.")
        name = FileValidator._safe_filename(getattr(django_file, "name", ""))
        if not name:
            raise ValueError("Invalid filename.")
        head = django_file.read(65536)
        django_file.seek(0)
        if head[:4] == b"PK\x03\x04":
            raise ValueError("This looks like an Excel .xlsx file. Export to CSV (UTF-8).")
        if not FileValidator._sniff_text(head):
            raise ValueError("File is not valid text/CSV.")
        return name
