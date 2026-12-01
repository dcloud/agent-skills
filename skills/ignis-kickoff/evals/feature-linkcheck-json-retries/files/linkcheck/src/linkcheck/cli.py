import argparse
import sys

import requests

from linkcheck.checker import check


def read_urls(path: str) -> list[str]:
    with open(path, encoding="utf-8") as f:
        lines = (line.strip() for line in f)
        return [line for line in lines if line and not line.startswith("#")]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="linkcheck")
    parser.add_argument("file")
    args = parser.parse_args(argv)

    session = requests.Session()
    broken = 0
    for url in read_urls(args.file):
        result = check(url, session)
        if not result.ok:
            broken += 1
            status = result.status if result.status is not None else "conn-error"
            print(f"BROKEN {status} {url}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
