from cookies import HttpCookie

class HttpResponse:
    def __init__(self, sock):
        self.status_line, self.headers, self.cookies, self.body = self._read_response(sock)

    def get_headers(self):
        return self.headers

    def get_body(self):
        return self.body
    
    def get_status_code(self):
        return int(self.status_line.split(" ")[1])

    def get_cookies(self):
        return self.cookies

    def _read_exact(self, sock, length, bodyInitial):
        body = bodyInitial
        while len(body) < length:
            chunk = sock.recv(min(4096, length - len(body)))
            if not chunk:
                raise Exception("Connection closed prematurely")
            body += chunk
        return body
    
    def _read_default(self, sock):
        body = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            body += chunk
        return body

    def _read_chunked(self, sock, bodyInitial=b""):
        body = b""
        while True:
            chunk_header = bodyInitial
            while b"\r\n" not in chunk_header:
                chunk_header += sock.recv(1)
            size_str = chunk_header.split(b"\r\n", 1)[0].strip()
            if not size_str:
                continue
            try:
                chunk_size = int(size_str, 16)
            except ValueError:
                raise Exception(f"Invalid chunk size: {size_str}")

            if chunk_size == 0:
                sock.recv(2)
                break

            chunk_data = bodyInitial[len(size_str) + 2:len(size_str) + 2 + chunk_size] if bodyInitial else b""
            while len(chunk_data) < chunk_size:
                part = sock.recv(min(4096, chunk_size - len(chunk_data)))
                if not part:
                    raise Exception("Connection closed in middle of chunk")
                chunk_data += part

            bodyInitial = bodyInitial[len(size_str) + chunk_size + 4: ] if bodyInitial else b""
            if (not bodyInitial):
                sock.recv(2)

            body += chunk_data

        return body
    
    def _read_response(self, sock):
        buffer = b""
        
        while True:
            if b"\r\n\r\n" in buffer:
                break
            chunk = sock.recv(4096)
            if not chunk:
                raise Exception("Connection closed while reading headers")
            buffer += chunk

        header_part, body_part = buffer.split(b"\r\n\r\n", 1)
        header_text = header_part.decode('utf-8', errors='replace')
        headers = {}
        cookies = []
        for line in header_text.split('\r\n')[1:]:
            if ':' in line:
                key, value = line.split(':', 1)
                if key == 'Set-Cookie':
                    cookies.append(HttpCookie.from_string(value.strip()))
                else:
                    headers[key.strip()] = value.strip()
        content_length = None
        is_chunked = False

        if 'Content-Length' in headers:
            content_length = int(headers['Content-Length'])
        if headers.get('Transfer-Encoding', '').lower() == 'chunked':
            is_chunked = True
        body = body_part

        if is_chunked:
            body = self._read_chunked(sock, body)
        elif content_length is not None:
            body += self._read_exact(sock, content_length, body_part)
        else:
            body += self._read_default(sock)
        return header_text.split('\r\n')[0], headers, cookies, body.decode('utf-8', errors='replace')
