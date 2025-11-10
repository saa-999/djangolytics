import numpy as np

class ColumnSelector:
    @staticmethod
    def numeric_columns(df, limit=50):
        return df.select_dtypes(include=[np.number]).columns.tolist()[:limit]

    @staticmethod
    def all_columns(df, limit=80):
        return df.columns.tolist()[:limit]
                                                                                                     