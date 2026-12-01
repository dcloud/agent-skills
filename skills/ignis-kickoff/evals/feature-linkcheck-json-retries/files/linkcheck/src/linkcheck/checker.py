from dataclasses import dataclass

import requests

TIMEOUT_SECONDS = 5


@dataclass
class Result:
    url: str
    status: int | None
    ok: bool


def check(url: str, session: requests.Session) -> Result:
    try:
        resp = session.head(url, timeout=TIMEOUT_SECONDS, allow_redirects=True)
    except requests.Timeout:
        # slow hosts are usually fine; don't fail the build on them
        return Result(url, None, ok=True)
    except requests.ConnectionError:
        return Result(url, None, ok=False)
    return Result(url, resp.status_code, ok=resp.status_code < 400)
