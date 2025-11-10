# Json/views.py  (أو json/views.py حسب اسم فولدر التطبيق)
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from django.utils.crypto import get_random_string
from django.http import HttpResponseForbidden

from .JSON_data_analysis.io.validators import FileValidator
from .JSON_data_analysis.io.json_reader import JSONReader
from .JSON_data_analysis.profiling.profiler import DataProfiler
from .JSON_data_analysis.visuals.plots import PlotBuilder
from .JSON_data_analysis.features.columns import ColumnSelector
from .JSON_data_analysis.infra.cache_store import CacheStore
from .JSON_data_analysis.infra.rate_limit import RateLimiter



def _secure(resp):
    resp["Content-Security-Policy"] = (
        "default-src 'none'; "
        "img-src 'self' data:; "
        "style-src 'self' 'unsafe-inline'; "
        "script-src 'self'; "
        "font-src 'self' data:; "
        "connect-src 'self'; "
        "frame-ancestors 'none'"
    )
    resp["X-Content-Type-Options"] = "nosniff"
    resp["X-Frame-Options"] = "DENY"
    resp["Referrer-Policy"] = "same-origin"
    return resp


def _client_id(request):
    return (request.META.get("REMOTE_ADDR", "") or "") + "|" + (request.META.get("HTTP_X_FORWARDED_FOR", "") or "")


def _ensure_cache_key(request):
    if "json_cache_key" not in request.session:
        request.session["json_cache_key"] = get_random_string(24)


def _build_ctx(request, lang):
    ctx = {
        "lang": lang,
        "page": "json",

        "error": None,
        "preview": None,
        "summary": None,
        "categoricals": None,
        "correlations": None,
        "outliers": None,
        "timeseries": None,
        "num_cols": [],
        "all_cols": [],
        "selected": {},
        "plots": [],
        "agg_list": ["sum","mean","median","std","count","min","max"],
    }

    df = None
    if request.method == "POST" and "uploaded_file" in request.FILES:
        try:
            f = request.FILES["uploaded_file"]
            FileValidator.validate_uploaded_file(f)
            df = JSONReader.read_json_to_df(f)
            key = CacheStore.cache_dataframe(df, request.session["json_cache_key"])
            request.session["df_key_json"] = key
        except ValueError as e:
            ctx["error"] = str(e) or "Invalid file or data."
    elif "df_key_json" in request.session:
        df = CacheStore.get_cached_dataframe(request.session["df_key_json"])

    if df is not None:
        profile = DataProfiler.profile_dataframe(df)
        ctx.update(profile)
        ctx["num_cols"] = ColumnSelector.numeric_columns(df)
        ctx["all_cols"] = ColumnSelector.all_columns(df)

        agg_choices = set(ctx["agg_list"])
        def _agg(v, default="sum"):
            return v if v in agg_choices else default

        opts = {
            "plot_heatmap": bool(request.POST.get("plot_heatmap")),
            "plot_hist": bool(request.POST.get("plot_hist")),
            "hist_col": request.POST.get("hist_col") if request.POST.get("hist_col") in ctx["num_cols"] else (ctx["num_cols"][0] if ctx["num_cols"] else None),
            "hist_bins": int(request.POST.get("hist_bins")) if request.POST.get("hist_bins") else 30,
            "plot_box": bool(request.POST.get("plot_box")),
            "box_cols": [c for c in request.POST.getlist("box_cols") if c in ctx["num_cols"]][:3],
            "plot_scatter": bool(request.POST.get("plot_scatter")),
            "scatter_x": request.POST.get("scatter_x") if request.POST.get("scatter_x") in ctx["num_cols"] else None,
            "scatter_y": request.POST.get("scatter_y") if request.POST.get("scatter_y") in ctx["num_cols"] else None,
            "plot_line": bool(request.POST.get("plot_line")),
            "line_x": request.POST.get("line_x") if request.POST.get("line_x") in ctx["all_cols"] else None,
            "line_y": request.POST.get("line_y") if request.POST.get("line_y") in ctx["num_cols"] else None,
            "line_agg": _agg(request.POST.get("line_agg", "sum"), "sum"),
            "plot_bar": bool(request.POST.get("plot_bar")),
            "bar_x": request.POST.get("bar_x") if request.POST.get("bar_x") in ctx["all_cols"] else None,
            "bar_y": request.POST.get("bar_y") if request.POST.get("bar_y") in ctx["num_cols"] else None,
            "bar_agg": _agg(request.POST.get("bar_agg", "sum"), "sum"),
        }
        ctx["selected"] = opts
        imgs, names = PlotBuilder.make_custom_plots(df, opts)
        ctx["plots"] = [{"src": s, "name": n} for s, n in zip(imgs, names)]

    return ctx


@require_http_methods(["GET", "POST"])
def json_en(request):
    if not RateLimiter.rate_limit_ok(_client_id(request)):
        return HttpResponseForbidden("Rate limit exceeded.")
    _ensure_cache_key(request)
    ctx = _build_ctx(request, "en")
    return _secure(render(request, "JSON/JSON_en.html", ctx))


@require_http_methods(["GET", "POST"])
def json_ar(request):
    if not RateLimiter.rate_limit_ok(_client_id(request)):
        return HttpResponseForbidden("Rate limit exceeded.")
    _ensure_cache_key(request)
    ctx = _build_ctx(request, "ar")
    return _secure(render(request, "JSON/JSON_ar.html", ctx))


@require_http_methods(["GET", "POST"])
def json_es(request):
    if not RateLimiter.rate_limit_ok(_client_id(request)):
        return HttpResponseForbidden("Rate limit exceeded.")
    _ensure_cache_key(request)
    ctx = _build_ctx(request, "es")
    return _secure(render(request, "JSON/JSON_es.html", ctx))


@require_http_methods(["GET", "POST"])
def upload_json_view(request):
    if not RateLimiter.rate_limit_ok(_client_id(request)):
        return HttpResponseForbidden("Rate limit exceeded.")
    _ensure_cache_key(request)
    lang = request.GET.get("lang", "en")
    ctx = _build_ctx(request, lang)
    tpl = {
        "en": "JSON/JSON_en.html",
        "ar": "JSON/JSON_ar.html",
        "es": "JSON/JSON_es.html",
    }.get(lang, "JSON/JSON_en.html")
    return _secure(render(request, tpl, ctx))
