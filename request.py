import random
import string
from urllib.parse import urlparse

class MultipartFormDataItem:
    def __init__(self, name, value, filename=None, content_type=None):
        self.name = name
        self.value = value
        self.filename = filename
        self.content_type = content_type

class MultipartFormData:
    def __init__(self, data, boundary=None):
        if not isinstance(data, dict):
            raise ValueError("Data must be a dictionary")
        self.data = data
        for key, value in data.items():
            if not isinstance(value, MultipartFormDataItem):
                raise ValueError(f"Value for key '{key}' must be an instance of MultipartFormDataItem")
        self.boundary = boundary

    def _get_boundary(self):
        if self.boundary is None:
            self.boundary = ''.join([random.choice(string.ascii_letters + string.digits) for _ in range(30)])
        return self.boundary

    def make_data(self):
        boundary = self._get_boundary()
        parts = []
        for key, item in self.data.items():
            parts.append(f"--{boundary}\r\n")
            if item.filename:
                parts.append(f'Content-Disposition: form-data; name="{key}"; filename="{item.filename}"\r\n')
            else:
                parts.append(f'Content-Disposition: form-data; name="{key}"\r\n')
            if item.content_type:
                parts.append(f'Content-Type: {item.content_type}\r\n\r\n')
            parts.append(f"{item.value}\r\n")
        parts.append(f"--{boundary}--\r\n")
        return ''.join(parts).encode('utf-8'), boundary

class HttpRequest:
    def __init__(self, method, url, headers=None, data=None, boundary=None):
        self.method = method
        self.url = url
        self.headers = headers or {}
        self.data = data
        self.host = urlparse(url).hostname
        self.path = urlparse(url).path or "/"
        self.boundary = boundary

    def get_request_line(self):
        return f"{self.method} {self.url} HTTP/1.1"

    def get_headers(self):
        headers = [f"{k}: {v}" for k, v in self.headers.items()]
        headers.append("Connection: close")
        return "\r\n".join(headers)

    def get_data(self):
        return self.data

    def _makeData(self, data, content_type="application/x-www-form-urlencoded", boundary=None):
        if data is None:
            return [None, None]

        if content_type == "application/x-www-form-urlencoded":
            if isinstance(data, dict):
                return ['&'.join(f"{key}={value}" for key, value in data.items()).encode('utf-8'), None]
            elif isinstance(data, str):
                return [data.encode('utf-8'), None]
            else:
                raise ValueError("Unsupported data type for application/x-www-form-urlencoded")
        elif content_type == "multipart/form-data":
            if isinstance(data, dict):
                form_data = MultipartFormData(data, boundary)
                return form_data.make_data()
            else:
                raise ValueError("Unsupported data type for multipart/form-data")
        elif content_type == "application/json":
            import json
            if isinstance(data, dict):
                return [json.dumps(data).encode('utf-8'), None]
            elif isinstance(data, str):
                return [data.encode('utf-8'), None]
            else:
                raise ValueError("Unsupported data type for application/json")
        elif content_type == "text/plain":
            if isinstance(data, str):
                return [data.encode('utf-8'), None]
            else:
                raise ValueError("Unsupported data type for text/plain")
        elif content_type == "application/octet-stream":
            if isinstance(data, bytes):
                return [data, None]
            else:
                raise ValueError("Unsupported data type for application/octet-stream")
        else:
            raise ValueError(f"Unsupported content type: {content_type}")
    
    def getRequest(self):
        if 'Host' not in self.headers:
            self.headers['Host'] = self.host

        data_bytes, boundary = self._makeData(self.data, self.headers.get('Content-Type', 'application/x-www-form-urlencoded'), self.boundary)
        if data_bytes is not None and 'Content-Length' not in self.headers:
            self.headers['Content-Length'] = str(len(data_bytes))
        if boundary:
            self.headers['Content-Type'] = f'multipart/form-data; boundary={boundary}'
        elif 'Content-Type' not in self.headers:
            self.headers['Content-Type'] = 'application/x-www-form-urlencoded'

        request_line = f"{self.method.upper()} {self.path} HTTP/1.1\r\n"
        headers_str = ''.join(f"{k}: {v}\r\n" for k, v in self.headers.items())
        request = request_line + headers_str + "\r\n"
        if data_bytes:
            request = request.encode('utf-8') + data_bytes
        else:
            request = request.encode('utf-8')

        return request