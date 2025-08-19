# session.py
from client import HttpClient
from request import HttpRequest
from urllib.parse import urlparse
from cookies import HttpCookie

class HttpSession:
    def __init__(self):
        self.cookies = []
        self.headers = {}

    def _make_request(self, method, url, **kwargs):
        if self.cookies:
            cookie_str = "; ".join([str(cookie) for cookie in self.cookies])
            kwargs.setdefault("headers", {})["Cookie"] = cookie_str

        final_headers = {**self.headers, **kwargs.get("headers", {})}
        kwargs["headers"] = final_headers

        response = getattr(HttpClient, method.lower())(url, **kwargs)
        self.cookies.extend(response.get_cookies())
        
        return response

    def get(self, url, **kwargs):
        return self._make_request("GET", url, **kwargs)

    def post(self, url, **kwargs):
        return self._make_request("POST", url, **kwargs)

    def put(self, url, **kwargs):
        return self._make_request("PUT", url, **kwargs)

    def patch(self, url, **kwargs):
        return self._make_request("PATCH", url, **kwargs)

    def head(self, url, **kwargs):
        return self._make_request("HEAD", url, **kwargs)

    def clear_cookies(self):
        self.cookies.clear()

    def get_cookies(self):
        return self.cookies

    def set_header(self, name, value):
        self.headers[name] = value

    def remove_header(self, name):
        self.headers.pop(name, None)
    
    def get_headers(self):
        return self.headers