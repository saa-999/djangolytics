import numpy as np
import pandas as pd
from django.utils.html import escape
from ..core.constants import PREVIEW_MAX_ROWS, PREVIEW_MAX_COLS

class DataProfiler:
    @staticmethod
    def _preview_table_data(df):
        # ناخذ الصفوف و العمدة 
        df2 = df.iloc[:PREVIEW_MAX_ROWS, :PREVIEW_MAX_COLS].copy() 
        df2 = df2.fillna("") # تنظيف اي خلية فارغة

        #============ حفظ الصفوف و الأعمده ==========
        headers = [escape(str(c)) for c in df2.columns]  # XSS ناخذ الأعمدة . حماية من ثغرة 
        rows = [[escape(str(v)) for v in r] for r in df2.itertuples(index=False, name=None)]
        return {"headers": headers, "rows": rows}

    @staticmethod
    def _basic_summary(df):
        shape = {"rows": int(df.shape[0]), "columns": int(df.shape[1])}
        dtypes = {escape(str(k)): escape(str(v)) for k, v in df.dtypes.items()}
        nulls = {escape(str(k)): int(v) for k, v in df.isna().sum().items()}
        num = df.select_dtypes(include=[np.number])
        desc = {}
        if not num.empty:
            s = num.describe(percentiles=[0.25, 0.5, 0.75]).T
            for c, row in s.iterrows():
                row_dict = row.to_dict()
                mapped = {}
                for k, v in row_dict.items():
                    if k == "25%": nk = "p25"
                    elif k == "50%": nk = "p50"
                    elif k == "75%": nk = "p75"
                    else: nk = k
                    mapped[nk] = float(v) if pd.notna(v) else None
                desc[escape(str(c))] = mapped
        return {"shape": shape, "dtypes": dtypes, "missing": nulls, "numeric_stats": desc}

    @staticmethod
    def _categorical_summary(df, top=10):
        obj = df.select_dtypes(include=["object", "category"])
        out = {}
        for c in obj.columns[:50]:
            vc = obj[c].astype(str).fillna("").value_counts().head(top)
            out[escape(str(c))] = [(escape(str(idx)), int(cnt)) for idx, cnt in vc.items()]
        return out

    @staticmethod
    def _correlation_values(df):
        num = df.select_dtypes(include=[np.number])
        if num.shape[1] < 2:
            return None, []
        corr = num.corr(numeric_only=True).replace([np.inf, -np.inf], np.nan).fillna(0.0)
        top = []
        cols = corr.columns.tolist()
        best = []
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                v = float(corr.iloc[i, j])
                best.append((abs(v), cols[i], cols[j], v))
        best.sort(reverse=True)
        for _, a, b, v in best[:10]:
            top.append((escape(str(a)), escape(str(b)), float(v)))
        return corr, top

    @staticmethod
    def detect_timeseries(df):
        for c in df.columns:
            try:
                s = pd.to_datetime(df[c], errors="coerce")
                if s.notna().sum() >= max(10, int(0.2 * len(s))):
                    s = s.dropna().sort_values()
                    if s.empty:
                        continue
                    deltas = s.diff().dropna()
                    trend = {
                        "min_date": str(s.min()),
                        "max_date": str(s.max()),
                        "median_step_seconds": float(deltas.dt.total_seconds().median()) if not deltas.empty else None,
                    }
                    return {"column": escape(str(c)), "trend": trend}
            except Exception:
                continue
        return None

    @staticmethod
    def iqr_outliers(df):
        num = df.select_dtypes(include=[np.number])
        report = {}
        for c in num.columns[:100]:
            s = num[c].dropna()
            if s.empty:
                continue
            q1 = float(s.quantile(0.25))
            q3 = float(s.quantile(0.75))
            iqr = q3 - q1
            if iqr <= 0:
                continue
            low = q1 - 1.5 * iqr
            high = q3 + 1.5 * iqr
            count = int(((s < low) | (s > high)).sum())
            report[escape(str(c))] = {"low": low, "high": high, "count": count}
        return report

    @staticmethod
    def profile_dataframe(df):
        prev = DataProfiler._preview_table_data(df)
        summ = DataProfiler._basic_summary(df)
        cats = DataProfiler._categorical_summary(df)
        corr, top = DataProfiler._correlation_values(df)
        out = DataProfiler.iqr_outliers(df)
        ts = DataProfiler.detect_timeseries(df)
        return {
            "preview": prev,
            "summary": summ,
            "categoricals": cats,
            "correlations": top,
            "outliers": out,
            "timeseries": ts,
        }

    @staticmethod
    def correlation_for_plot(df):
        corr, _ = DataProfiler._correlation_values(df)
        return corr
