import os, re
from ..core.constants import MAX_FILE_SIZE_BYTES, ALLOWED_CONTENT_TYPES, FALLBACK_CONTENT_TYPES

class FileValidator:
    @staticmethod
    def _safe_filename(name):
        name = os.path.basename(name or "").strip() # ناخذ مسار الملف الصحيح
        if "\x00" in name: # نتحقق من اسم الملف
            return ""
        low = name.lower()
        if not (low.endswith(".xlsx") or low.endswith(".xls")):
            return ""
        base, ext = os.path.splitext(name)# ext نحط اسم المتداد في 
        base = re.sub(r"[^\w\.\-\s]", "_", base, flags=re.UNICODE)
        base = re.sub(r"\s+", "_", base).strip("_")
        base = base.replace(".", "_")
        if not base:
            base = "data"
        return (base[:80] + ext.lower())

    @staticmethod
    def validate_uploaded_file(django_file):
        if not django_file:
            raise ValueError("No file provided.")
        if django_file.size > MAX_FILE_SIZE_BYTES:
            raise ValueError("File too large.")
        ct = getattr(django_file, "content_type", "") or ""
        name = str(getattr(django_file, "name", "")).lower()
        ext_ok = name.endswith(".xlsx") or name.endswith(".xls")
        if ct not in ALLOWED_CONTENT_TYPES and not (ct in FALLBACK_CONTENT_TYPES and ext_ok):
            raise ValueError(f"Unsupported content type: {ct or 'unknown'}.")
        safe = FileValidator._safe_filename(getattr(django_file, "name", ""))
        if not safe:
            raise ValueError("Invalid filename.")
        return safe
