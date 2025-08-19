import socket
import ssl
from urllib.parse import urlparse
from response import HttpResponse
from request import HttpRequest
from utils import getPort

class HttpClient:
    max_deep_level = 30
    default_headers = {
        "User-Agent": "HttpClient/1.0",
        "Accept": "*/*",
        "Connection": "close"
    }

    @staticmethod
    def _request(method, url, headers={}, data=None, port=None, boundary=None, deepLevel = 0):
        if method.upper() not in ["POST", "PUT", "PATCH"] and data is not None:
            raise ValueError("Data should not be provided for GET or HEAD requests")
        
        parsed = urlparse(url)

        host = parsed.hostname
        path = parsed.path or "/"
        query = parsed.query
        if query:
            path += "?" + query
        port = getPort(parsed)

        if not host:
            raise ValueError("Invalid URL: missing hostname")

        socket_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if parsed.scheme == "https":
            context = ssl.create_default_context()
            socket_client = context.wrap_socket(socket_client, server_hostname=host)

        try:
            socket_client.connect((host, port))
            socket_client.settimeout(10)

            headers = {**HttpClient.default_headers, **dict(headers)}

            http_request = HttpRequest(
                method=method.upper(),
                url=url,
                headers=headers,
                data=data,
                boundary=boundary
            )

            request = http_request.getRequest()
            socket_client.sendall(request)

            response = HttpResponse(sock=socket_client)
            if response.get_status_code() // 100 == 3:
                if deepLevel >= HttpClient.max_deep_level:
                    raise Exception("Maximum redirect depth reached")
                location = response.get_headers().get("Location")
                if location:
                    new_headers = {k: v for k, v in headers.items() if k.lower() not in ['host', 'content-length', 'content-type']}
                    for cookie in response.get_cookies():
                        if "Cookie" in new_headers:
                            new_headers["Cookie"] += f"; {cookie}"
                        else:
                            new_headers["Cookie"] = cookie
                    if method.upper() != 'HEAD' and 1 <= response.get_status_code() % 10 <= 3:
                        new_method = "GET"
                        new_data = None 
                    else:
                        new_method = method.upper()
                        new_data = data
                    new_response = HttpClient._request(new_method, location, new_headers, new_data, port, boundary, deepLevel + 1)
                    new_response.cookies.extend(response.get_cookies())
                    return new_response
            return response
        except Exception as e:
            return f"Error: {e}"
        finally:
            socket_client.close()

    @staticmethod
    def get(url, headers={}, data=None, port=None, boundary=None):
        return HttpClient._request("GET", url, headers, None, port, boundary)

    @staticmethod
    def post(url, headers={}, data=None, port=None, boundary=None):
        return HttpClient._request("POST", url, headers, data, port, boundary)

    @staticmethod
    def put(url, headers={}, data=None, port=None, boundary=None):
        return HttpClient._request("PUT", url, headers, data, port, boundary)

    @staticmethod
    def patch(url, headers={}, data=None, port=None, boundary=None):
        return HttpClient._request("PATCH", url, headers, data, port, boundary)

    @staticmethod
    def head(url, headers={}, data=None, port=None, boundary=None):
        return HttpClient._request("HEAD", url, headers, None, port, boundary)
