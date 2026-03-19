from django.db import connection
from django.http import JsonResponse
from django.core.cache import cache


def health_view(_request):
    return JsonResponse({"status": "ok"})


def readiness_view(_request):
    db_ok = True
    redis_ok = True

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        db_ok = False

    try:
        cache_key = "healthcheck_ping"
        cache.set(cache_key, "ok", timeout=10)
        redis_ok = cache.get(cache_key) == "ok"
    except Exception:
        redis_ok = False

    status_code = 200 if db_ok and redis_ok else 503
    return JsonResponse(
        {
            "status": "ready" if status_code == 200 else "not_ready",
            "checks": {"database": db_ok, "redis": redis_ok},
        },
        status=status_code,
    )
