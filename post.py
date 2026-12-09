#!/usr/bin/env python3
"""Publish due, approved posts from queue.json to Instagram. Standard library only."""
import json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

API = os.environ.get("IG_API", "https://graph.facebook.com/v25.0")
MAX_LATE = timedelta(hours=36)   # older than this is skipped, never posted late


def call(method, path, **params):
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        url, data = f"{url}?{data.decode()}", None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Authorization": f"Bearer {os.environ['IG_TOKEN']}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path}: {e.code} {e.read().decode()[:500]}")


def account_id():
    """The Instagram account's numeric ID (not secret), kept in ig_id.txt."""
    with open("ig_id.txt") as f:
        return f.read().strip()


def media_url(name):
    base = os.environ.get("MEDIA_BASE") or (
        f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/{os.environ['GITHUB_SHA']}/media")
    return f"{base}/{urllib.parse.quote(name)}"


def wait_ready(cid):
    for _ in range(60):
        status = call("GET", cid, fields="status_code").get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram could not process the media ({status})")
        time.sleep(float(os.environ.get("POLL_SECONDS", "10")))
    raise RuntimeError("Instagram took too long to process the media")


def container(user, files, caption):
    def one(name, **extra):
        if name.lower().endswith((".mp4", ".mov")):
            extra.setdefault("media_type", "REELS")
            return call("POST", f"{user}/media", video_url=media_url(name), **extra)["id"]
        return call("POST", f"{user}/media", image_url=media_url(name), **extra)["id"]

    if len(files) == 1:
        cid = one(files[0], caption=caption)
    else:  # carousel, images only
        children = [one(f, is_carousel_item="true") for f in files]
        for c in children:
            wait_ready(c)
        cid = call("POST", f"{user}/media", media_type="CAROUSEL",
                   children=",".join(children), caption=caption)["id"]
    wait_ready(cid)
    return cid


def save(queue):
    with open("queue.json", "w") as f:
        json.dump(queue, f, indent=2, ensure_ascii=False)
        f.write("\n")
    if os.environ.get("GITHUB_ACTIONS"):
        subprocess.run(["git", "commit", "-am", "Update post status"], check=True)
        subprocess.run(["git", "pull", "--rebase"], check=True)
        subprocess.run(["git", "push"], check=True)


def main():
    with open("queue.json") as f:
        queue = json.load(f)
    now = datetime.now(timezone.utc)
    failed = False
    user = None
    for post in queue:
        if post.get("status") or not post.get("approved"):
            continue
        due = datetime.fromisoformat(post["publish_at"])
        if due > now:
            continue
        if now - due > MAX_LATE:
            post["status"] = "missed"
            save(queue)
            print(f"MISSED {post['id']}")
            failed = True
            continue
        try:
            user = user or account_id()
            # Never double post: look for the same caption already on the account.
            recent = call("GET", f"{user}/media", fields="caption,timestamp", limit=10).get("data", [])
            same = any(
                m.get("caption", "").strip() == post["caption"].strip()
                and datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z") > due - timedelta(days=1)
                for m in recent)
            if not same:
                cid = container(user, post["files"], post["caption"])
                call("POST", f"{user}/media_publish", creation_id=cid)
            post["status"] = "posted"
            save(queue)
            print(f"POSTED {post['id']}")
        except RuntimeError as e:
            print(f"FAILED {post['id']}: {e}")
            failed = True
        break  # at most one post per run
    sys.exit(1 if failed else 0)   # a failed run makes GitHub email you


if __name__ == "__main__":
    main()
