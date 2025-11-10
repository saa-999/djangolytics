import io
import pandas as pd

class ExcelReader:
    @staticmethod
    def read_excel_to_df(django_file):
        raw = django_file.read()
        attempts = [
            {"engine": None},
            {"engine": "openpyxl"}, 
            {"engine": "xlrd"},
            {"engine": "calamine"},
        ]
        for opt in attempts:
            try:
                bio = io.BytesIO(raw)
                kwargs = {"sheet_name": 0}
                if opt["engine"] is not None:
                    kwargs["engine"] = opt["engine"]
                df = pd.read_excel(bio, **kwargs)
                if df is None or df.empty:
                    continue
                df.columns = [str(c).replace("\r", " ").replace("\n", " ").replace("\t", " ").strip()[:200] for c in df.columns]
                return df
            except Exception:
                continue
        raise ValueError("Failed to parse Excel. Upload a valid .xlsx/.xls file.")
