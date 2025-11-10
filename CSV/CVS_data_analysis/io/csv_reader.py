import io, csv
import pandas as pd

class CSVReader:
    @staticmethod
    def _pick_encoding(raw_bytes):
        trials = ["utf-8-sig", "utf-8", "cp1256", "cp1252", "latin1"]
        for enc in trials:
            try:
                raw_bytes.decode(enc, errors="strict")
                return enc
            except Exception:
                continue
        return "utf-8-sig"

    @staticmethod
    def _pick_separator(text):
        try:
            dialect = csv.Sniffer().sniff(text, delimiters=[",", ";", "\t", "|"])
            return dialect.delimiter
        except Exception:
            counts = {",": text.count(","), ";": text.count(";"), "\t": text.count("\t"), "|": text.count("|")}
            return max(counts.items(), key=lambda x: x[1])[0]

    @staticmethod
    def read_csv_to_df(django_file):
        import re
        raw = django_file.read()
        enc0 = CSVReader._pick_encoding(raw)
        sample_text = raw[:262144].decode(enc0, errors="replace")
        sep = CSVReader._pick_separator(sample_text)
        encodings = [enc0, "utf-8", "utf-8-sig", "cp1256", "cp1252", "latin1"]
        engines = ["python", "c"]
        for enc in encodings:
            text = raw.decode(enc, errors="replace")
            for eng in engines:
                try:
                    buf = io.StringIO(text)
                    df = pd.read_csv(buf, sep=sep, engine=eng, low_memory=False, on_bad_lines="skip")
                    if df.empty:
                        raise ValueError("CSV is empty.")
                    cols = []
                    for c in df.columns:
                        s = str(c)
                        s = re.sub(r"[\r\n\t]+", " ", s).strip()
                        cols.append(s[:200])
                    df.columns = cols
                    return df
                except Exception:
                    continue
        raise ValueError("Failed to parse CSV. Save as UTF-8 (comma-separated).")
