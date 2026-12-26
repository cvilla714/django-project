from vercel.headers import set_headers


class VercelHeadersMiddleware:
    """Lets the Vercel Blob library read the credentials Vercel sends with each request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        set_headers(request.headers)
        try:
            return self.get_response(request)
        finally:
            set_headers(None)
