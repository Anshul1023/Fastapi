import time
from fastapi import FastAPI, Request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

REQS = Counter("http_requests_total","Total HTTP requests",["method","path","status"])
LAT  = Histogram("http_request_duration_seconds","HTTP request latency (seconds)",["method","path"])

def install_metrics(app: FastAPI) -> None:
    @app.middleware("http")
    async def _prom_mw(request: Request, call_next):
        start = time.perf_counter()
        resp = await call_next(request)
        LAT.labels(request.method, request.url.path).observe(time.perf_counter()-start)
        REQS.labels(request.method, request.url.path, str(resp.status_code)).inc()
        return resp

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

from prometheus_client import Counter as _Counter
CACHE_HIT  = _Counter("cache_hits_total","Cache hits",["keyspace"])
CACHE_MISS = _Counter("cache_miss_total","Cache misses",["keyspace"])

def record_cache_hit(space: str):
    CACHE_HIT.labels(space).inc()

def record_cache_miss(space: str):
    CACHE_MISS.labels(space).inc()
