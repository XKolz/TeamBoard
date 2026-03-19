import contextvars

request_id_var = contextvars.ContextVar("request_id", default="-")


class RequestIDLogFilter:
    def filter(self, record):
        if not hasattr(record, "request_id"):
            record.request_id = request_id_var.get()
        return True
