"""Check that every GitHub link in README.md still opens. Needs only Python."""
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"


def problem(url: str) -> str | None:
    """None when the page opens, otherwise what went wrong. Tries three times."""
    error = ""
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "link-check"})
            with urllib.request.urlopen(request, timeout=20):
                return None
        except urllib.error.HTTPError as e:
            error = f"HTTP {e.code}"
            if e.code == 404:
                break
        except OSError as e:
            error = str(e)
        time.sleep(5 * (attempt + 1))
    return error


def main() -> int:
    urls = sorted(set(re.findall(r"\]\((https://[^)]+)\)", README.read_text(encoding="utf-8"))))
    if not urls:
        print("No links found: is README.md empty?")
        return 1
    with ThreadPoolExecutor(max_workers=4) as pool:
        broken = [(u, p) for u, p in zip(urls, pool.map(problem, urls)) if p]
    for url, why in broken:
        print(f"BROKEN {why}: {url}")
    print(f"{len(urls)} links, {len(broken)} broken")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
