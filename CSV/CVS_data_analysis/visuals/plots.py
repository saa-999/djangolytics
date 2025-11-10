import io, base64, re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from ..profiling.profiler import DataProfiler

class PlotBuilder:
    @staticmethod
    def _b64_png(fig):
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight")
        plt.close(fig)
        buf.seek(0)
        return "data:image/png;base64," + base64.b64encode(buf.read()).decode("utf-8")

    @staticmethod
    def correlation_heatmap_image(corr):
        if corr is None:
            return None
        cols = corr.columns.tolist()
        fig, ax = plt.subplots(figsize=(6, 5))
        im = ax.imshow(corr.values, aspect="auto")
        ax.set_xticks(range(len(cols)))
        ax.set_yticks(range(len(cols)))
        ax.set_xticklabels(cols, rotation=45, ha="right", fontsize=8)
        ax.set_yticklabels(cols, fontsize=8)
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        return PlotBuilder._b64_png(fig)

    @staticmethod
    def _downsample_series(s, n=5000):
        if len(s) <= n:
            return s
        return s.sample(n=n, random_state=42)

    @staticmethod
    def _is_integer_like(s):
        try:
            a = pd.to_numeric(s, errors="coerce").dropna()
            if a.empty:
                return False
            return np.all(np.isclose(a % 1, 0))
        except Exception:
            return False

    @staticmethod
    def histogram_image(df, col, bins=30):
        s = pd.to_numeric(df[col], errors="coerce")
        s = s.dropna()
        if s.empty:
            return None
        if PlotBuilder._is_integer_like(df[col]) and s.nunique() <= 50:
            vc = s.value_counts().sort_index()
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.bar(vc.index.astype(int), vc.values)
            ax.xaxis.set_major_locator(MaxNLocator(integer=True, prune="both"))
            for tick in ax.get_xticklabels():
                tick.set_rotation(45)
                tick.set_ha("right")
            ax.set_title(f"Histogram: {col}")
            ax.set_xlabel(col)
            ax.set_ylabel("Count")
            return PlotBuilder._b64_png(fig)
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.hist(PlotBuilder._downsample_series(s), bins=bins)
        ax.set_title(f"Histogram: {col}")
        ax.set_xlabel(col)
        ax.set_ylabel("Count")
        return PlotBuilder._b64_png(fig)

    @staticmethod
    def boxplot_image(df, cols):
        data, labels = [], []
        for c in cols:
            s = pd.to_numeric(df[c], errors="coerce").dropna()
            if not s.empty:
                data.append(PlotBuilder._downsample_series(s))
                labels.append(c)
        if not data:
            return None
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.boxplot(data, labels=labels, vert=True, showfliers=True)
        ax.set_title("Boxplot")
        return PlotBuilder._b64_png(fig)

    @staticmethod
    def scatter_image(df, xcol, ycol):
        x = pd.to_numeric(df[xcol], errors="coerce")
        y = pd.to_numeric(df[ycol], errors="coerce")
        m = x.notna() & y.notna()
        if m.sum() < 2:
            return None
        xs = PlotBuilder._downsample_series(x[m])
        ys = PlotBuilder._downsample_series(y[m])
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.scatter(xs.values, ys.values, s=8)
        ax.set_title(f"Scatter: {xcol} vs {ycol}")
        ax.set_xlabel(xcol)
        ax.set_ylabel(ycol)
        return PlotBuilder._b64_png(fig)

    @staticmethod
    def _agg_series(s, method):
        if method == "sum": return s.sum()
        if method == "mean": return s.mean()
        if method == "median": return s.median()
        if method == "std": return s.std()
        if method == "count": return s.count()
        if method == "min": return s.min()
        if method == "max": return s.max()
        return s.sum()

    @staticmethod
    def _group_xy(df, xcol, ycol, agg):
        x = df[xcol]
        y = pd.to_numeric(df[ycol], errors="coerce")
        if x.dtype == "O":
            try:
                x_try = pd.to_datetime(x, errors="coerce")
                if x_try.notna().sum() > 0:
                    x = x_try
            except Exception:
                pass
        if np.issubdtype(getattr(x, "dtype", object), np.datetime64):
            xg = x.dt.to_period("Y").astype(str)
        else:
            xg = x.astype(str)
        d = pd.DataFrame({"_x": xg, "_y": y}).dropna()
        if d.empty:
            return None
        g = d.groupby("_x")["_y"].apply(lambda s: PlotBuilder._agg_series(s, agg)).reset_index()
        g = g.sort_values("_x")
        return g

    @staticmethod
    def line_image(df, xcol, ycol, agg):
        g = PlotBuilder._group_xy(df, xcol, ycol, agg)
        if g is None or g.empty:
            return None
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.plot(g["_x"], g["_y"], marker="o")
        for tick in ax.get_xticklabels():
            tick.set_rotation(45)
            tick.set_ha("right")
        ax.set_title(f"Line: {ycol} ({agg}) by {xcol}")
        ax.set_xlabel(xcol)
        ax.set_ylabel(f"{ycol} ({agg})")
        return PlotBuilder._b64_png(fig)

    @staticmethod
    def bar_image(df, xcol, ycol, agg):
        g = PlotBuilder._group_xy(df, xcol, ycol, agg)
        if g is None or g.empty:
            return None
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.bar(g["_x"], g["_y"])
        for tick in ax.get_xticklabels():
            tick.set_rotation(45)
            tick.set_ha("right")
        ax.set_title(f"Bar: {ycol} ({agg}) by {xcol}")
        ax.set_xlabel(xcol)
        ax.set_ylabel(f"{ycol} ({agg})")
        return PlotBuilder._b64_png(fig)

    @staticmethod
    def make_custom_plots(df, options):
        imgs, names = [], []
        corr = DataProfiler.correlation_for_plot(df)
        if options.get("plot_heatmap") and corr is not None:
            img = PlotBuilder.correlation_heatmap_image(corr)
            if img:
                imgs.append(img); names.append("correlation_heatmap.png")
        if options.get("plot_hist") and options.get("hist_col"):
            img = PlotBuilder.histogram_image(df, options["hist_col"], bins=int(options.get("hist_bins", 30)))
            if img:
                imgs.append(img); names.append(f"hist_{options['hist_col']}.png")
        if options.get("plot_box"):
            cols = options.get("box_cols", [])
            if not cols:
                from ..features.columns import ColumnSelector
                cols = ColumnSelector.numeric_columns(df)[:1]
            img = PlotBuilder.boxplot_image(df, cols)
            if img:
                safe = "_".join([re.sub(r'[^A-Za-z0-9_-]+','', c) for c in cols]) or "box"
                imgs.append(img); names.append(f"box_{safe}.png")
        if options.get("plot_scatter") and options.get("scatter_x") and options.get("scatter_y"):
            img = PlotBuilder.scatter_image(df, options["scatter_x"], options["scatter_y"])
            if img:
                imgs.append(img); names.append(f"scatter_{options['scatter_x']}__{options['scatter_y']}.png")
        if options.get("plot_line") and options.get("line_x") and options.get("line_y"):
            img = PlotBuilder.line_image(df, options["line_x"], options["line_y"], options.get("line_agg", "sum"))
            if img:
                imgs.append(img); names.append(f"line_{options['line_y']}_by_{options['line_x']}.png")
        if options.get("plot_bar") and options.get("bar_x") and options.get("bar_y"):
            img = PlotBuilder.bar_image(df, options["bar_x"], options["bar_y"], options.get("bar_agg", "sum"))
            if img:
                imgs.append(img); names.append(f"bar_{options['bar_y']}_by_{options['bar_x']}.png")
        return imgs, names
