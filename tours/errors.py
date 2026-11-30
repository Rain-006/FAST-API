import logging
from django.http import JsonResponse
from rest_framework.response import Response
from rest_framework.views import exception_handler

log = logging.getLogger(__name__)


class BadGateway(Exception):
    """Внешний сервис недоступен → 502."""


def api_exception_handler(exc, context):
    if isinstance(exc, BadGateway):
        return Response({"error": "bad_gateway", "detail": str(exc)}, status=502)
    response = exception_handler(exc, context)
    if response is None:  # необработанная ошибка сервера
        log.exception("Unhandled error", exc_info=exc)
        return Response({"error": "server_error", "detail": "Внутренняя ошибка сервера"}, status=500)
    detail = response.data
    response.data = {"error": f"http_{response.status_code}", "detail": detail}
    return response


def not_found(request, exception=None):
    return JsonResponse({"error": "http_404", "detail": "Страница не найдена"}, status=404)


def server_error(request):
    return JsonResponse({"error": "server_error", "detail": "Внутренняя ошибка сервера"}, status=500)
