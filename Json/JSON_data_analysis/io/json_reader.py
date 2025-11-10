import io, json
import pandas as pd

class JSONReader:
    @staticmethod
    def _try_lines_mode(raw):
        try:
            bio = io.BytesIO(raw)
            df = pd.read_json(bio, lines=True)
            if df is not None and not df.empty:
                return df
        except Exception:
            pass
        try:
            text = raw.decode("utf-8", errors="replace")
            rows = [json.loads(line) for line in text.splitlines() if line.strip()]
            if rows:
                return pd.DataFrame(rows)
        except Exception:
            pass
        return None

    @staticmethod
    def read_json_to_df(django_file):
        raw = django_file.read()
        try:
            obj = json.loads(raw.decode("utf-8", errors="replace"))
            if isinstance(obj, list):
                if not obj:
                    raise ValueError("Empty JSON array.")
                if isinstance(obj[0], dict):
                    df = pd.DataFrame(obj)
                else:
                    df = pd.DataFrame({"value": obj})
                df.columns = [str(c).replace("\r"," ").replace("\n"," ").replace("\t"," ").strip()[:200] for c in df.columns]
                return df
            if isinstance(obj, dict):
                if all(isinstance(v, list) for v in obj.values()):
                    df = pd.DataFrame(obj)
                else:
                    df = pd.json_normalize(obj)
                df.columns = [str(c).replace("\r"," ").replace("\n"," ").replace("\t"," ").strip()[:200] for c in df.columns]
                return df
        except Exception:
            pass
        df = JSONReader._try_lines_mode(raw)
        if df is not None and not df.empty:
            df.columns = [str(c).replace("\r"," ").replace("\n"," ").replace("\t"," ").strip()[:200] for c in df.columns]
            return df
        raise ValueError("Failed to parse JSON. Upload a valid .json/.ndjson file.")
