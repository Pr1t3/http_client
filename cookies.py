class HttpCookie:
    def __init__(self, name, value, path=None, domain=None, expires=None, httponly=False, secure=False):
        self.Name = name
        self.Value = value
        self.Path = path
        self.Domain = domain
        self.Expires = expires
        self.HttpOnly = httponly
        self.Secure = secure

    @classmethod
    def from_string(cls, cookie_string):
        parts = cookie_string.split(';')
        name_value = parts[0].strip().split('=', 1)
        name = name_value[0]
        value = name_value[1] if len(name_value) > 1 else ''
        kwargs = {
            'path': None,
            'domain': None,
            'expires': None,
            'httponly': False,
            'secure': False
        }
        for part in parts[1:]:
            item = part.strip()
            if '=' in item:
                k, v = item.split('=', 1)
                k = k.lower()
                if k == 'path':
                    kwargs['path'] = v
                elif k == 'domain':
                    kwargs['domain'] = v
                elif k == 'expires':
                    kwargs['expires'] = v
            else:
                if item.lower() == 'httponly':
                    kwargs['httponly'] = True
                elif item.lower() == 'secure':
                    kwargs['secure'] = True
        return cls(name, value, **kwargs)
    
    def __str__(self):
        parts = [f"{self.Name}={self.Value}"]
        if self.Path:
            parts.append(f"Path={self.Path}")
        if self.Domain:
            parts.append(f"Domain={self.Domain}")
        if self.Expires:
            parts.append(f"Expires={self.Expires}")
        if self.HttpOnly:
            parts.append("HttpOnly")
        if self.Secure:
            parts.append("Secure")
        return '; '.join(parts)
    
    def __repr__(self):
        return f"HttpCookie(Name={self.Name}, Value={self.Value}, Path={self.Path}, Domain={self.Domain}, Expires={self.Expires}, HttpOnly={self.HttpOnly}, Secure={self.Secure})"