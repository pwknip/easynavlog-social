#!/usr/bin/env python3
"""Publish due, approved posts from queue.json to Instagram and the Facebook Page. Standard library only."""
import json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

API = os.environ.get("IG_API", "https://graph.facebook.com/v25.0")
MAX_LATE = timedelta(hours=36)   # older than this is skipped, never posted late
UPLOAD = os.environ.get("FB_UPLOAD", "https://rupload.facebook.com/video-upload/v25.0")
VIDEO = (".mp4", ".mov")


def send(req, what):
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{what}: {e.code} {e.read().decode()[:500]}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"{what}: {e.reason}")


def call(method, path, token=None, **params):
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        url, data = f"{url}?{data.decode()}", None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Authorization": f"Bearer {token or os.environ['IG_TOKEN']}"})
    return send(req, f"{method} {path}")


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
        if name.lower().endswith(VIDEO):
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


def page_id():
    """The Facebook Page's numeric ID (not secret), kept in fb_page_id.txt."""
    with open("fb_page_id.txt") as f:
        return f.read().strip()


def page_token(page):
    """Facebook posts must use the Page's own token. Never print it: Actions logs are public."""
    token = call("GET", page, fields="access_token").get("access_token")
    if not token:
        raise RuntimeError("No Page access token. The token is missing access to the Facebook Page.")
    return token


def already_there(items, text_key, time_key, caption, due):
    """Never double post: look for the same caption published at or after the due time (a retry after a partial failure)."""
    return any(
        m.get(text_key, "").strip() == caption.strip()
        and datetime.strptime(m[time_key], "%Y-%m-%dT%H:%M:%S%z") > due - timedelta(minutes=5)
        for m in items)


def post_instagram(post, due):
    user = account_id()
    recent = call("GET", f"{user}/media", fields="caption,timestamp", limit=10).get("data", [])
    if already_there(recent, "caption", "timestamp", post["caption"], due):
        return
    cid = container(user, post["files"], post["caption"])
    call("POST", f"{user}/media_publish", creation_id=cid)


def facebook_reel(page, token, name, caption):
    video = call("POST", f"{page}/video_reels", token, upload_phase="start")["video_id"]
    with open(os.path.join("media", name), "rb") as f:
        data = f.read()
    req = urllib.request.Request(f"{UPLOAD}/{video}", data=data, method="POST", headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data)),
        "Content-Type": "application/octet-stream"})
    if not send(req, "Facebook video upload").get("success"):
        raise RuntimeError("Facebook did not accept the video upload")
    call("POST", f"{page}/video_reels", token, upload_phase="finish", video_id=video,
         video_state="PUBLISHED", description=caption)
    # Facebook processes after accepting. Report a rejection; otherwise leave it to finish.
    for _ in range(30):
        try:
            status = call("GET", video, token, fields="status").get("status", {})
        except RuntimeError:
            return   # it was accepted, so never risk posting it twice
        phases = [status.get(k, {}).get("status") for k in ("processing_phase", "publishing_phase")]
        if "error" in phases or status.get("video_status") == "error":
            raise RuntimeError("Facebook could not process the video")
        if phases[1] == "complete":
            return
        time.sleep(float(os.environ.get("POLL_SECONDS", "10")))


def post_facebook(post, due):
    page, files, caption = page_id(), post["files"], post["caption"]
    token = page_token(page)
    recent = call("GET", f"{page}/published_posts", token, fields="message,created_time", limit=10).get("data", [])
    if already_there(recent, "message", "created_time", caption, due):
        return
    if len(files) == 1 and files[0].lower().endswith(VIDEO):
        facebook_reel(page, token, files[0], caption)
    elif len(files) == 1:
        call("POST", f"{page}/photos", token, url=media_url(files[0]), message=caption)
    else:  # several photos in one post
        attached = {}
        for i, name in enumerate(files):
            photo = call("POST", f"{page}/photos", token, url=media_url(name), published="false")["id"]
            attached[f"attached_media[{i}]"] = json.dumps({"media_fbid": photo})
        call("POST", f"{page}/feed", token, message=caption, **attached)


PLATFORMS = {"instagram": post_instagram, "facebook": post_facebook}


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
    for post in queue:
        if post.get("status") or not post.get("approved"):
            continue
        due = datetime.fromisoformat(post["publish_at"])
        if due > now:
            continue
        done = post.setdefault("done", [])
        if now - due > MAX_LATE:
            post["status"] = "missed"
            save(queue)
            print(f"MISSED {post['id']} (posted to: {', '.join(done) or 'nothing'})")
            failed = True
            continue
        sent = False
        for name, publish in PLATFORMS.items():
            if name in done:
                continue
            try:
                publish(post, due)
            except (RuntimeError, OSError) as e:
                print(f"FAILED {post['id']} on {name}: {e}")
                failed = True
                continue
            done.append(name)
            sent = True
            if len(done) == len(PLATFORMS):
                post["status"] = "posted"
            save(queue)   # saved per platform, so a retry never repeats the one that worked
            print(f"POSTED {post['id']} on {name}")
        if sent:
            break  # at most one post per run
    sys.exit(1 if failed else 0)   # a failed run makes GitHub email you


if __name__ == "__main__":
    main()
