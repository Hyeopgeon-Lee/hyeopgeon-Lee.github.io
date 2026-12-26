"""Read only public GitHub pull request metadata; publish a coherent snapshot."""
import datetime as dt
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
INPUT = ROOT / "_data/contributions.json"
OUTPUT = ROOT / "_data/contribution_status.json"
OWNER = "hyeopgeon-lee"

def normalize(item, payload):
    expected = f"https://github.com/{item['repo']}/pull/{item['pr']}"
    if payload.get("html_url", "").lower() != expected.lower():
        raise ValueError("Unexpected pull request URL")
    if payload.get("number") != item["pr"] or payload.get("user", {}).get("login", "").lower() != OWNER:
        raise ValueError("Unexpected PR author or number")
    state = payload.get("state")
    if state not in {"open", "closed"} or not isinstance(payload.get("merged"), bool) or (payload["merged"] and state != "closed"):
        raise ValueError("Unexpected pull request state")
    created = payload.get("created_at")
    merged = payload.get("merged_at")
    if not created or (payload["merged"] and not merged):
        raise ValueError("Missing PR date")
    def local_time(s):
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(dt.timezone(dt.timedelta(hours=9))).isoformat() if s else None
    return {"state": "merged" if payload["merged"] else state, "created_at": local_time(created), "merged_at": local_time(merged)}

def fetch(item):
    req = urllib.request.Request(f"https://api.github.com/repos/{item['repo']}/pulls/{item['pr']}", headers={"Accept": "application/vnd.github+json", "User-Agent": "prof-k-bigdata-public-contributions", "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=20) as response:
        return normalize(item, json.load(response))

def build(items, loader=fetch):
    records = {item["key"]: loader(item) for item in items}
    if len(records) != len(items):
        raise ValueError("Duplicate contribution keys")
    counts = {s: sum(row["state"] == s for row in records.values()) for s in ("open", "merged", "closed")}
    return {"checked_at": dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat(timespec="seconds"), "counts": counts, "records": records}

def main():
    items = json.loads(INPUT.read_text(encoding="utf-8"))
    try:
        snapshot = build(items)
    except Exception as exc:
        if not OUTPUT.exists():
            raise
        print(f"GitHub status refresh unavailable: {type(exc).__name__}. Keeping timestamped verified snapshot.")
        return
    temp = OUTPUT.with_suffix(".tmp")
    temp.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUTPUT)
    print("GitHub PR status:", snapshot["counts"], "checked:", snapshot["checked_at"])

if __name__ == "__main__":
    main()
