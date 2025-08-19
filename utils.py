def getPort(parsed):
    port = parsed.port
    if port is None:
        if parsed.scheme == "https":
            port = 443
        else:
            port = 80
    return port