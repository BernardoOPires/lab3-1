import os
import sys
import csv
import time
import argparse
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Dict, Iterable, List, Optional

import requests
from requests.adapters import HTTPAdapter
from requests.exceptions import ReadTimeout, ChunkedEncodingError, ConnectionError as ReqConnectionError
from urllib3.util.retry import Retry
from urllib3.exceptions import ProtocolError
from dateutil import parser as dtparser

GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"

def make_session() -> requests.Session:
    s = requests.Session()
    retry = Retry(
        total=8,
        backoff_factor=2.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("POST",),
        raise_on_status=False,
        respect_retry_after_header=True,
    )
    adapter = HTTPAdapter(max_retries=retry, pool_connections=10, pool_maxsize=10)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    s.headers.update({"Accept": "application/json"})
    return s

SESSION = make_session()

def env_token() -> str:
    tok = os.getenv("GITHUB_TOKEN", "").strip()
    if not tok:
        print("ERRO: defina GITHUB_TOKEN no ambiente.", file=sys.stderr)
        sys.exit(1)
    return tok

def gh_post(query: str, variables: Dict, token: str, timeout_sec: int = 120) -> Dict:
    global SESSION
    attempts = 5
    for i in range(attempts):
        try:
            headers = {"Authorization": f"bearer {token}"}
            if i >= 2:
                headers["Connection"] = "close"
            r = SESSION.post(
                GITHUB_GRAPHQL_URL,
                json={"query": query, "variables": variables},
                headers=headers,
                timeout=timeout_sec,
            )
            if 500 <= r.status_code < 600:
                if i < attempts - 1:
                    time.sleep(1.5 * (i + 1))
                    continue
                raise RuntimeError(f"GitHub GraphQL HTTP {r.status_code}: {r.text[:400]}")
            if r.status_code != 200:
                raise RuntimeError(f"GitHub GraphQL HTTP {r.status_code}: {r.text[:400]}")
            data = r.json()
            if "errors" in data:
                msg = str(data["errors"])
                if i < attempts - 1 and any(x in msg for x in ("Something went wrong", "Internal", "timed out")):
                    time.sleep(1.5 * (i + 1))
                    continue
                raise RuntimeError(f"GitHub GraphQL error: {msg}")
            return data["data"]
        except (ReadTimeout, ChunkedEncodingError, ReqConnectionError, ProtocolError) as e:
            SESSION = make_session()
            if i < attempts - 1:
                time.sleep(1.5 * (i + 1))
                continue
            raise RuntimeError("Falha de rede/stream ao falar com GitHub GraphQL após múltiplas tentativas.") from e
    raise RuntimeError("Falha ao obter resposta do GitHub após múltiplas tentativas.")

def iso_to_dt(s: Optional[str]) -> Optional[datetime]:
    if not s:
        return None
    return dtparser.isoparse(s)

def hours_between(a: datetime, b: datetime) -> float:
    return abs((b - a).total_seconds()) / 3600.0

def safe_len(s: Optional[str]) -> int:
    return len(s) if s else 0

def ensure_dir_for(path: str) -> None:
    d = os.path.dirname(path)
    if d and not os.path.exists(d):
        os.makedirs(d, exist_ok=True)

@dataclass
class RepoRow:
    owner: str
    name: str
    url: str
    stars: int
    forks: int
    has_issues: bool
    default_branch: Optional[str]
    open_prs: int
    closed_prs: int
    merged_prs: int

@dataclass
class PrRow:
    repo_full: str
    pr_number: int
    pr_url: str
    state: str
    created_at: str
    closed_at: Optional[str]
    merged_at: Optional[str]
    hours_to_last_status: float
    changed_files: int
    additions: int
    deletions: int
    body_chars: int
    participants: int
    comments: int
    reviews: int

SEARCH_REPOS_QUERY = """
query($q:String!, $first:Int!, $after:String) {
  search(query:$q, type: REPOSITORY, first:$first, after:$after) {
    repositoryCount
    pageInfo { hasNextPage endCursor }
    edges {
      node {
        ... on Repository {
          nameWithOwner
          name
          owner { login }
          url
          stargazerCount
          forkCount
          hasIssuesEnabled
          defaultBranchRef { name }
          pullRequests(states: OPEN) { totalCount }
          closed: pullRequests(states: CLOSED) { totalCount }
          merged: pullRequests(states: MERGED) { totalCount }
        }
      }
    }
  }
}
"""

PRS_QUERY = """
query($owner:String!, $name:String!, $first:Int!, $after:String) {
  repository(owner:$owner, name:$name) {
    pullRequests(
      first: $first
      after: $after
      states: [CLOSED, MERGED]
      orderBy: { field: UPDATED_AT, direction: DESC }
    ) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number
        url
        state
        createdAt
        closedAt
        mergedAt
        changedFiles
        additions
        deletions
        bodyText
        participants { totalCount }
        comments { totalCount }
        reviews { totalCount }
      }
    }
  }
}
"""

def fetch_top_repos(token: str, limit: int, stars_min: int, page_size: int = 30, sleep_secs: float = 0.8) -> List[RepoRow]:
    rows: List[RepoRow] = []
    q = f"stars:>={stars_min} sort:stars-desc"
    after = None
    while len(rows) < limit:
        data = gh_post(
            SEARCH_REPOS_QUERY,
            {"q": q, "first": min(page_size, limit - len(rows)), "after": after},
            token,
        )
        s = data["search"]
        for e in s["edges"]:
            n = e["node"]
            rows.append(
                RepoRow(
                    owner=n["owner"]["login"],
                    name=n["name"],
                    url=n["url"],
                    stars=n["stargazerCount"],
                    forks=n["forkCount"],
                    has_issues=n["hasIssuesEnabled"],
                    default_branch=(n["defaultBranchRef"]["name"] if n["defaultBranchRef"] else None),
                    open_prs=n["pullRequests"]["totalCount"],
                    closed_prs=n["closed"]["totalCount"],
                    merged_prs=n["merged"]["totalCount"],
                )
            )
            if len(rows) >= limit:
                break
        if not s["pageInfo"]["hasNextPage"]:
            break
        after = s["pageInfo"]["endCursor"]
        if sleep_secs > 0:
            time.sleep(sleep_secs)
    return rows[:limit]

def repo_has_100_prs(repo: RepoRow) -> bool:
    return (repo.closed_prs + repo.merged_prs) >= 100

def collect_prs_for_repo(token: str, owner: str, name: str, prs_limit: int) -> Iterable[PrRow]:
    after = None
    fetched = 0
    while True:
        data = gh_post(
            PRS_QUERY,
            {"owner": owner, "name": name, "first": min(30, prs_limit - fetched), "after": after},
            token,
        )
        prc = data["repository"]["pullRequests"]
        for pr in prc["nodes"]:
            created = iso_to_dt(pr["createdAt"])
            last_status = iso_to_dt(pr["mergedAt"]) or iso_to_dt(pr["closedAt"])
            if not created or not last_status:
                continue
            reviews = pr["reviews"]["totalCount"]
            if reviews < 1:
                continue
            hrs = hours_between(created, last_status)
            if hrs < 1.0:
                continue
            yield PrRow(
                repo_full=f"{owner}/{name}",
                pr_number=pr["number"],
                pr_url=pr["url"],
                state=pr["state"],
                created_at=pr["createdAt"],
                closed_at=pr["ClosedAt"] if False else pr["closedAt"],
                merged_at=pr["mergedAt"],
                hours_to_last_status=round(hrs, 3),
                changed_files=pr["changedFiles"],
                additions=pr["additions"],
                deletions=pr["deletions"],
                body_chars=safe_len(pr["bodyText"]),
                participants=pr["participants"]["totalCount"],
                comments=pr["comments"]["totalCount"],
                reviews=reviews,
            )
            fetched += 1
            if fetched >= prs_limit:
                break
        if fetched >= prs_limit or not prc["pageInfo"]["hasNextPage"]:
            break
        after = prc["pageInfo"]["endCursor"]
        time.sleep(0.8)

def write_csv(path: str, rows: Iterable[dict], header: List[str]) -> None:
    ensure_dir_for(path)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        for r in rows:
            w.writerow(r)

def main() -> None:
    ap = argparse.ArgumentParser(description="Lab03S01 - Coleta de PRs e métricas")
    ap.add_argument("--owner-limit", type=int, default=200)
    ap.add_argument("--stars-min", type=int, default=10000)
    ap.add_argument("--prs-per-repo", type=int, default=300)
    ap.add_argument("--out-prefix", type=str, default="out/lab03")
    ap.add_argument("--repos-only", action="store_true")
    ap.add_argument("--fast-repos", action="store_true")
    args = ap.parse_args()

    token = env_token()

    if args.fast_repos:
        page_size = 80
        sleep_secs = 0.2
    else:
        page_size = 30
        sleep_secs = 0.8

    repos = fetch_top_repos(token, limit=args.owner_limit, stars_min=args.stars_min, page_size=page_size, sleep_secs=sleep_secs)
    repos_sel = [r for r in repos if repo_has_100_prs(r)]

    repos_csv = f"{args.out_prefix}_repos.csv"
    write_csv(
        repos_csv,
        (asdict(r) for r in repos_sel),
        header=[
            "owner", "name", "url", "stars", "forks", "has_issues",
            "default_branch", "open_prs", "closed_prs", "merged_prs",
        ],
    )

    prs_rows: List[Dict] = []
    if not args.repos_only and args.prs_per_repo > 0:
        for r in repos_sel:
            for pr in collect_prs_for_repo(token, r.owner, r.name, prs_limit=args.prs_per_repo):
                prs_rows.append(asdict(pr))
        prs_csv = f"{args.out_prefix}_prs.csv"
        write_csv(
            prs_csv,
            prs_rows,
            header=[
                "repo_full", "pr_number", "pr_url", "state", "created_at",
                "closed_at", "merged_at", "hours_to_last_status", "changed_files",
                "additions", "deletions", "body_chars", "participants",
                "comments", "reviews",
            ],
        )
        print(f"OK: {len(prs_rows)} PRs salvos em {prs_csv}")
    else:
        print("Pulando coleta de PRs (--repos-only ou --prs-per-repo <= 0).")

    print(f"OK: {len(repos_sel)} repositórios salvos em {repos_csv}")

if __name__ == "__main__":
    main()
