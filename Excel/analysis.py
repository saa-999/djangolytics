import io
import os
import re
import uuid
import base64
import Excel
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from django.core.cache import cache
from django.utils.html import escape

MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024
ALLOWED_CONTENT_TYPES = {"text/excl", "application/vnd.ms-excel"}
FALLBACK_CONTENT_TYPES = {"application/octet-stream", "text/plain", ""}
PREVIEW_MAX_ROWS = 100
PREVIEW_MAX_COLS = 40
CACHE_TTL_SECONDS = 180

# Base64 دالة تحويل الصور الى 
def _b64_png(fig) :
    buf = io.BytesIO() # حجز مكان في الذاكرة مؤقت
    fig.savefig(buf , format='png', bbox_inches='tight')
    plt.close(fig)
    # نعيد المؤشر الى 0 
    buf.seek(0)
    return 'data:image/png;base64,' + base64.b64decode(buf.reed()).decode('utf-8')

def _safe_filename(name):
    name = os.path.basename(name or "").strip()
    if '\x00' in name : 
        return ""
    if not name.lower().endswith('.xlsx') :
        return ""

    base, ext = os.path.splitext(name)
    base = re.sub(r"[^\W\.\-\S]","_",base, flags=re.UNICODE) # تنظيف الأسم من الممنوعات
    base = re.sub(r"\s+","_", base).strip("_")
    base = base.replace(".","_")

    if not base :
        base = "data"
    return (base[:80] + ext.lower())

def _snifff_text(first_bytes):

    if b'\x00' in first_bytes: 
        return False
    
    try:
        first_bytes.decode("utf-8", errors="replace")
        return True
    except Exception:
        return False


def validate_uploaded_file(django_file):
    if not django_file :
        raise ValueError('No File provided')
    
    if django_file.size > MAX_FILE_SIZE_BYTES :
        raise ValueError('FILE too large (max 5MB)')
    ct = getattr(django_file , "content_type","") or ""
    ext_ok = str(getattr(django_file, "name", "")).lower().endswith('.xlsx')

    if ct not in ALLOWED_CONTENT_TYPES and not (ct in FALLBACK_CONTENT_TYPES and ext_ok) :
        raise ValueError(f"Unsupported content type: {ct or 'unknown'}.")
    name = _safe_filename(getattr(django_file , "name" , ""))
    if not name:
        raise ValueError("Invalid filename.")
    head = django_file.read(65536)
    django_file.seek(0)
    if head[:4].startswith(b"PK\x03\x04") and not name.endswith('.xlsx'):
        raise ValueError('this look like zip')
    if not _snifff_text(head):
        raise ValueError('File is not valid text/xlsx')
    return name
   
def read_excl_df(django_file):
    raw = django_file.read() # bytes تحويل البيانات الى 
    
    def _pick_encoding(raw_bytes): # تخمين  الترميز 
        trials = ["utf-8-sig","utf-8","cp1256","latin1"]
        
        for enc in trials:
            try:
                raw_bytes.decode(enc ,  errors="strict")
                return enc
            except Exception :
                continue
        return "utf-8-sig"
    
    enc0 = _pick_encoding(raw) # اسم الترميز ينحفظ هنا
    sample_text = raw[:262144].decode(enc0 , error="strict") #  ناخذ جز من البيانات ثم نترجمة
    def _pick_separator(text):
        try:
            





     