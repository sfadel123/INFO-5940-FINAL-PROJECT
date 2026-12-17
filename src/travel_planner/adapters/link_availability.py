"""Bounded HTTPS availability checks for already reviewed source links."""
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from ipaddress import ip_address
from socket import getaddrinfo, SOCK_STREAM
from subprocess import run, TimeoutExpired
from time import monotonic
from urllib.parse import urljoin, urlsplit


def validated_url(url):
    try:
        if not isinstance(url, str) or not url or len(url) > 2048 or any(
            ord(char) <= 32 or ord(char) == 127 or char == "\\" for char in url
        ):
            return None
        parsed = urlsplit(url)
        host = parsed.hostname
        if (parsed.scheme != "https" or not host or "." not in host or ":" in host
                or parsed.username is not None or parsed.password is not None
                or parsed.port not in (None, 443) or parsed.query
                or not all(c.isascii() and (c.isalnum() or c in ".-") for c in host)):
            return None
        return parsed._replace(fragment="").geturl()
    except ValueError:
        return None


def fetch_status(url, timeout, *, page=False):
    """Resolve once, then connect only to a validated address with TLS hostname checks."""
    deadline = monotonic() + timeout
    host = urlsplit(url).hostname
    workers = ThreadPoolExecutor(max_workers=1)
    try:
        addresses = workers.submit(getaddrinfo, host, 443, 0, SOCK_STREAM).result(timeout=timeout)
    finally:
        workers.shutdown(wait=False, cancel_futures=True)
    ips = [ip_address(address[4][0]) for address in addresses]
    if not ips or any(not ip.is_global or ip.is_multicast or ip.is_reserved for ip in ips):
        return None, None
    remaining = deadline - monotonic()
    if remaining <= 0:
        return None, None
    bound = str(ips[0]) if ips[0].version == 4 else f"[{ips[0]}]"
    if page:
        # Same pinned TLS destination as availability checks. Never follow redirects here.
        result = run(["curl","--disable","--silent","--proto","=https","--noproxy","*",
                      "--resolve",f"{host}:443:{bound}","--max-time",str(remaining),
                      "--range","0-262143","--max-filesize","262144",
                      "--write-out","\n%{http_code}\n%{redirect_url}","--url",url],
                     capture_output=True,timeout=remaining)
        if result.returncode:
            return None, None
        body,status,redirect = result.stdout.rsplit(b"\n",2)
        return int(status), (redirect or body).decode("utf-8","replace")
    # A HEAD request observes availability without retrieving a page body.
    result = run(["curl", "--disable", "--silent", "--head", "--proto", "=https",
                  "--noproxy", "*", "--resolve", f"{host}:443:{bound}",
                  "--max-time", str(remaining), "--max-filesize", "32768",
                  "--output", "/dev/null", "--write-out", "%{http_code}\n%{redirect_url}",
                  "--url", url], capture_output=True, text=True, timeout=remaining)
    if result.returncode:
        return None, None
    status, _, redirect = result.stdout.partition("\n")
    return int(status), redirect


def check_links(urls, *, fetch=fetch_status, clock=monotonic):
    """Results follow saved activity order. None means unavailable or unchecked."""
    deadline = clock() + 120
    remaining_requests = 40
    outcomes = {}

    def check(url):
        nonlocal remaining_requests
        for depth in range(2):
            seconds = min(5, deadline - clock())
            if remaining_requests <= 0 or seconds <= 0:
                return None
            remaining_requests -= 1
            try:
                status, redirect = fetch(url, seconds)
            except (OSError, TimeoutError, TimeoutExpired, ValueError):
                return None
            if status is None or status in (401, 403, 405, 429, 501):
                return None
            if 200 <= status < 300:
                return True
            if status in (301, 302, 303, 307, 308):
                if depth or not redirect:
                    return None
                url = validated_url(urljoin(url, redirect))
                if url is None:
                    return None
            else:
                return False
        return None

    ordered = []
    for source in urls:
        url = validated_url(source)
        if url is None:
            ordered.append(None)
            continue
        if url not in outcomes:
            outcomes[url] = check(url)
        ordered.append(outcomes[url])
    return ordered
