#!/usr/bin/env python3
"""Collect REAL public GitHub data for a user and write data/github.json.

Sources: GitHub REST + GraphQL APIs. No data is ever fabricated:
- A section that cannot be fetched keeps its last successful value (or null) and an entry is added to `errors`.
- `generatedAt` only changes when the data actually changes, so scheduled runs do not create empty commits.
- The token is read from GITHUB_TOKEN / GH_TOKEN and is never written to disk.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

USER = os.environ.get("GH_USER", "PRASAD966")
OUT = Path(__file__).resolve().parent.parent / "data" / "github.json"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
API = "https://api.github.com"
SCOPE = (
    "Public GitHub data for the account, refreshed on a schedule (not real-time). "
    "Language bytes are repository code volume, not personal proficiency. "
    "Private contributions appear only if enabled on the GitHub profile."
)


def request(path: str, body: dict | None = None, retries: int = 3):
    url = path if path.startswith("http") else API + path
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-analytics-script", "X-GitHub-Api-Version": "2022-11-28"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r), r.headers
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) and e.headers.get("X-RateLimit-Remaining") == "0":
                reset = int(e.headers.get("X-RateLimit-Reset", "0"))
                raise RuntimeError(f"rate limited until {datetime.fromtimestamp(reset, timezone.utc).isoformat()}") from e
            if e.code >= 500 and attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"HTTP {e.code} for {url}") from e
        except urllib.error.URLError as e:
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"network error for {url}: {e.reason}") from e
    raise RuntimeError("unreachable")


def paginate(path: str):
    page, out = 1, []
    while True:
        sep = "&" if "?" in path else "?"
        items, _ = request(f"{path}{sep}per_page=100&page={page}")
        out.extend(items)
        if len(items) < 100:
            return out
        page += 1


def load_previous() -> dict:
    try:
        return json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def main() -> int:
    prev = load_previous()
    errors: list[str] = []
    result = {
        "scope": SCOPE,
        "user": prev.get("user"),
        "stars": prev.get("stars"),
        "repos": prev.get("repos", []),
        "languages": prev.get("languages"),
        "contributions": prev.get("contributions"),
        "pullRequests": prev.get("pullRequests"),
    }

    try:
        u, _ = request(f"/users/{USER}")
        result["user"] = {"login": u["login"], "publicRepos": u["public_repos"], "followers": u["followers"], "following": u["following"], "url": u["html_url"]}
    except RuntimeError as e:
        errors.append(f"user: {e}")

    repos = None
    try:
        raw = paginate(f"/users/{USER}/repos?type=owner&sort=pushed")
        repos = [r for r in raw if not r.get("private")]
        result["repos"] = [
            {"name": r["name"], "description": r.get("description"), "language": r.get("language"), "stars": r.get("stargazers_count", 0), "url": r["html_url"], "pushedAt": r.get("pushed_at") or r.get("updated_at"), "fork": bool(r.get("fork"))}
            for r in repos
        ]
        result["stars"] = sum(r.get("stargazers_count", 0) for r in repos)
    except RuntimeError as e:
        errors.append(f"repos: {e}")

    if repos is not None:
        langs: dict[str, int] = {}
        failed = 0
        for r in repos:
            if r.get("fork") or r.get("size", 0) == 0:  # skip forks and empty repositories
                continue
            try:
                data, _ = request(f"/repos/{USER}/{r['name']}/languages")
                for k, v in data.items():
                    langs[k] = langs.get(k, 0) + v
            except RuntimeError as e:
                failed += 1
                errors.append(f"languages/{r['name']}: {e}")
        if langs or failed == 0:
            result["languages"] = sorted(({"name": k, "bytes": v} for k, v in langs.items()), key=lambda x: -x["bytes"])

    try:
        s, _ = request(f"/search/issues?q=author:{USER}+type:pr&per_page=1")
        result["pullRequests"] = s["total_count"]
    except RuntimeError as e:
        errors.append(f"pullRequests: {e}")

    if TOKEN:
        to = datetime.now(timezone.utc).replace(microsecond=0)
        frm = to - timedelta(days=364)
        q = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){
          contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
        try:
            d, _ = request(API + "/graphql", {"query": q, "variables": {"login": USER, "from": frm.isoformat(), "to": to.isoformat()}})
            if "errors" in d:
                raise RuntimeError(d["errors"][0].get("message", "graphql error"))
            cal = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            days = [{"date": x["date"], "count": x["contributionCount"]} for w in cal["weeks"] for x in w["contributionDays"]]
            result["contributions"] = {"total": cal["totalContributions"], "from": frm.date().isoformat(), "to": to.date().isoformat(), "days": days}
        except (RuntimeError, KeyError, TypeError) as e:
            errors.append(f"contributions: {e}")
    else:
        errors.append("contributions: no token available (GraphQL requires authentication); last successful value kept")

    result["errors"] = errors
    changed = {k: v for k, v in result.items() if k != "errors"} != {k: v for k, v in prev.items() if k not in ("errors", "generatedAt")}
    result["generatedAt"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat() if (changed or not prev.get("generatedAt")) else prev["generatedAt"]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(OUT)
    print(f"wrote {OUT} | changed={changed} | errors={len(errors)}")
    for e in errors:
        print("  warn:", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
