#!/usr/bin/env python3
"""
Boost F1 — Meta Graph API Auto-Publisher (Zero external dependencies)
Publishes:
  - 3:4 Posters (or 16:9 images) to Facebook Page feed + automatic first comment with link to boostf1.com
  - 9:16 Vertical Reels (MP4) via Meta 3-step video_reels upload API + automatic first comment with link
  - Maintains social-assets/fb-published.json log to prevent duplicate posts
  - Supports --check (verify token & page) and --exchange-long-token (get never-expiring Page token)

Credentials loaded from .env.facebook (gitignored) or environment variables:
  FB_PAGE_ID=...
  FB_PAGE_ACCESS_TOKEN=...
"""

import argparse
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = REPO_ROOT / ".env.facebook"
LOG_FILE = REPO_ROOT / "social-assets" / "fb-published.json"
GRAPH_VERSION = "v21.0"
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_VERSION}"


def load_env(env_path: Path = ENV_FILE) -> dict[str, str]:
    env: dict[str, str] = {}
    if env_path.exists():
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            env[k] = v
    for key in ("FB_PAGE_ID", "FB_PAGE_ACCESS_TOKEN", "FB_APP_ID", "FB_APP_SECRET"):
        if os.environ.get(key):
            env[key] = os.environ[key]
    return env


def api_request(
    url: str,
    method: str = "GET",
    data: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 120,
) -> dict[str, Any]:
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        try:
            err_json = json.loads(body)
        except Exception:
            err_json = {"raw": body}
        raise RuntimeError(f"Meta Graph API HTTP {e.code} on {url}:\n{json.dumps(err_json, ensure_ascii=False, indent=2)}") from e


def encode_multipart(fields: dict[str, str], file_field: str, file_path: Path) -> tuple[bytes, str]:
    boundary = f"----BoostF1Boundary{uuid.uuid4().hex}"
    parts: list[bytes] = []
    for k, v in fields.items():
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{k}"\r\n\r\n'
            f"{v}\r\n".encode("utf-8")
        )
    mime = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
    file_bytes = file_path.read_bytes()
    parts.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="{file_field}"; filename="{file_path.name}"\r\n'
        f"Content-Type: {mime}\r\n\r\n".encode("utf-8")
    )
    parts.append(file_bytes)
    parts.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def load_log() -> dict[str, Any]:
    if not LOG_FILE.exists():
        return {"posts": []}
    return json.loads(LOG_FILE.read_text(encoding="utf-8"))


def save_log(log_data: dict[str, Any]) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text(json.dumps(log_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def already_published(log_data: dict[str, Any], slug: str, post_type: str) -> dict[str, Any] | None:
    for entry in log_data.get("posts", []):
        if entry.get("slug") == slug and entry.get("type") == post_type:
            return entry
    return None


def post_first_comment(object_id: str, token: str, comment_text: str) -> dict[str, Any]:
    payload = urllib.parse.urlencode({
        "message": comment_text,
        "access_token": token,
    }).encode("utf-8")
    return api_request(
        f"{GRAPH_BASE}/{object_id}/comments",
        method="POST",
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )


def strip_raw_url_from_caption(caption: str) -> str:
    """Keep caption clean so the link lives in the first comment (better Facebook reach)."""
    cleaned_lines = []
    for line in caption.splitlines():
        if "boostf1.com/articulo/" in line.lower():
            cleaned_lines.append("👉 Link directo a la nota completa en el primer comentario 👇")
        else:
            cleaned_lines.append(line)
    return "\n".join(cleaned_lines).strip()


def cmd_check(env: dict[str, str]) -> None:
    page_id = env.get("FB_PAGE_ID", "")
    token = env.get("FB_PAGE_ACCESS_TOKEN", "")
    if not page_id or not token:
        raise SystemExit(
            f"Faltan FB_PAGE_ID o FB_PAGE_ACCESS_TOKEN. Créalos en {ENV_FILE} (ver .env.facebook.example)."
        )
    qs = urllib.parse.urlencode({
        "fields": "id,name,followers_count,fan_count,link",
        "access_token": token,
    })
    page_info = api_request(f"{GRAPH_BASE}/{page_id}?{qs}")
    print(json.dumps({"status": "ok", "page": page_info}, ensure_ascii=False, indent=2))


def cmd_exchange_long_token(app_id: str, app_secret: str, user_token: str, page_id: str | None, save: bool) -> None:
    # Step 1: Exchange short-lived user token -> 60-day long-lived user token
    qs1 = urllib.parse.urlencode({
        "grant_type": "fb_exchange_token",
        "client_id": app_id,
        "client_secret": app_secret,
        "fb_exchange_token": user_token,
    })
    res1 = api_request(f"{GRAPH_BASE}/oauth/access_token?{qs1}")
    long_user_token = res1.get("access_token")
    if not long_user_token:
        raise RuntimeError(f"No se obtuvo long-lived user token: {res1}")

    # Step 2: Fetch Pages with never-expiring Page Access Tokens
    qs2 = urllib.parse.urlencode({
        "fields": "id,name,access_token",
        "access_token": long_user_token,
    })
    res2 = api_request(f"{GRAPH_BASE}/me/accounts?{qs2}")
    pages = res2.get("data", [])
    if not pages:
        raise RuntimeError("No se encontraron páginas asociadas a este usuario/token.")

    chosen = None
    if page_id:
        for p in pages:
            if p.get("id") == page_id:
                chosen = p
                break
    if not chosen:
        chosen = pages[0]

    out = {
        "chosen_page_id": chosen["id"],
        "chosen_page_name": chosen["name"],
        "available_pages": [{"id": p["id"], "name": p["name"]} for p in pages],
        "saved_to_env": False,
    }
    if save:
        ENV_FILE.write_text(
            f"# Boost F1 Meta Graph API credentials (gitignored)\n"
            f"FB_PAGE_ID={chosen['id']}\n"
            f"FB_PAGE_ACCESS_TOKEN={chosen['access_token']}\n",
            encoding="utf-8",
        )
        out["saved_to_env"] = True
        out["env_path"] = str(ENV_FILE)
    print(json.dumps(out, ensure_ascii=False, indent=2))


def cmd_publish_photo(
    env: dict[str, str],
    slug: str,
    image_path: Path,
    caption: str,
    link: str,
    first_comment: bool,
    force: bool,
) -> None:
    page_id = env.get("FB_PAGE_ID", "")
    token = env.get("FB_PAGE_ACCESS_TOKEN", "")
    if not page_id or not token:
        raise SystemExit(f"Faltan FB_PAGE_ID o FB_PAGE_ACCESS_TOKEN en {ENV_FILE}.")

    log_data = load_log()
    if not force:
        prev = already_published(log_data, slug, "photo")
        if prev:
            print(json.dumps({"status": "skipped_duplicate", "previous": prev}, ensure_ascii=False, indent=2))
            return

    final_caption = caption
    body, content_type = encode_multipart(
        {"caption": final_caption, "published": "true", "access_token": token},
        file_field="source",
        file_path=image_path,
    )
    res = api_request(
        f"{GRAPH_BASE}/{page_id}/photos",
        method="POST",
        data=body,
        headers={"Content-Type": content_type},
    )
    post_id = res.get("post_id") or res.get("id")

    comment_res = None
    if first_comment and link and post_id:
        time.sleep(2.0)
        comment_text = f"🏁 Lee la nota completa y los datos en Boost F1:\n👉 {link}"
        try:
            comment_res = post_first_comment(post_id, token, comment_text)
        except Exception as exc:
            comment_res = {"skipped_comment": f"Requiere permiso pages_manage_engagement (el enlace ya quedó en el texto del post): {exc}"}

    entry = {
        "slug": slug,
        "type": "photo",
        "photo_id": res.get("id"),
        "post_id": post_id,
        "comment_id": comment_res.get("id") if isinstance(comment_res, dict) else None,
        "link": link,
        "image": str(image_path),
        "published_at": datetime.now(timezone.utc).isoformat(),
    }
    log_data.setdefault("posts", []).append(entry)
    save_log(log_data)
    print(json.dumps({"status": "published", "entry": entry, "comment": comment_res}, ensure_ascii=False, indent=2))


def cmd_publish_reel(
    env: dict[str, str],
    slug: str,
    video_path: Path,
    caption: str,
    link: str,
    first_comment: bool,
    force: bool,
) -> None:
    page_id = env.get("FB_PAGE_ID", "")
    token = env.get("FB_PAGE_ACCESS_TOKEN", "")
    if not page_id or not token:
        raise SystemExit(f"Faltan FB_PAGE_ID o FB_PAGE_ACCESS_TOKEN en {ENV_FILE}.")

    log_data = load_log()
    if not force:
        prev = already_published(log_data, slug, "reel")
        if prev:
            print(json.dumps({"status": "skipped_duplicate", "previous": prev}, ensure_ascii=False, indent=2))
            return

    # Step 1: Initialize Reels upload session
    start_payload = urllib.parse.urlencode({
        "upload_phase": "start",
        "access_token": token,
    }).encode("utf-8")
    start_res = api_request(
        f"{GRAPH_BASE}/{page_id}/video_reels",
        method="POST",
        data=start_payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    video_id = start_res.get("video_id")
    upload_url = start_res.get("upload_url") or f"https://rupload.facebook.com/video-upload/{GRAPH_VERSION}/{video_id}"
    if not video_id:
        raise RuntimeError(f"Meta Reels start no devolvió video_id: {start_res}")

    # Step 2: Upload raw MP4 bytes to rupload.facebook.com
    video_bytes = video_path.read_bytes()
    api_request(
        upload_url,
        method="POST",
        data=video_bytes,
        headers={
            "Authorization": f"OAuth {token}",
            "offset": "0",
            "file_size": str(len(video_bytes)),
            "Content-Type": "application/octet-stream",
        },
        timeout=300,
    )

    # Step 3: Finish & publish Reel
    final_caption = caption
    finish_payload = urllib.parse.urlencode({
        "upload_phase": "finish",
        "video_id": video_id,
        "video_state": "PUBLISHED",
        "description": final_caption,
        "access_token": token,
    }).encode("utf-8")
    finish_res = api_request(
        f"{GRAPH_BASE}/{page_id}/video_reels",
        method="POST",
        data=finish_payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=180,
    )

    # Step 4: Post first comment with direct link to boostf1.com (best-effort if pages_manage_engagement granted)
    comment_res = None
    if first_comment and link:
        time.sleep(5.0)
        comment_text = f"🏁 Nota completa, tablas y análisis en Boost F1:\n👉 {link}"
        try:
            comment_res = post_first_comment(video_id, token, comment_text)
        except Exception as exc:
            comment_res = {"skipped_comment": f"Requiere permiso pages_manage_engagement (el enlace ya quedó en la descripción del Reel): {exc}"}

    entry = {
        "slug": slug,
        "type": "reel",
        "video_id": video_id,
        "post_id": finish_res.get("post_id") or video_id,
        "comment_id": comment_res.get("id") if isinstance(comment_res, dict) else None,
        "link": link,
        "video": str(video_path),
        "published_at": datetime.now(timezone.utc).isoformat(),
    }
    log_data.setdefault("posts", []).append(entry)
    save_log(log_data)
    print(json.dumps({"status": "published", "entry": entry, "finish": finish_res, "comment": comment_res}, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Boost F1 Facebook Meta Graph API Publisher")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="Verify FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN")
    group.add_argument("--photo", action="store_true", help="Publish a 3:4/16:9 photo post + first comment link")
    group.add_argument("--reel", action="store_true", help="Publish a 9:16 MP4 Reel + first comment link")
    group.add_argument("--exchange-long-token", action="store_true", help="Convert short User Token into permanent Page Access Token")

    parser.add_argument("--slug", help="Article slug (used for duplicate log & default link)")
    parser.add_argument("--image", help="Path to image file for --photo")
    parser.add_argument("--video", help="Path to MP4 file for --reel")
    parser.add_argument("--caption", help="Inline caption text")
    parser.add_argument("--caption-file", help="Path to UTF-8 text file with caption")
    parser.add_argument("--link", help="Article URL for first comment (defaults to https://boostf1.com/articulo/<slug>)")
    parser.add_argument("--no-first-comment", action="store_true", help="Do not post link in first comment")
    parser.add_argument("--force", action="store_true", help="Publish even if slug+type already exists in fb-published.json")

    parser.add_argument("--app-id", help="Meta App ID (for --exchange-long-token)")
    parser.add_argument("--app-secret", help="Meta App Secret (for --exchange-long-token)")
    parser.add_argument("--user-token", help="Short-lived User Access Token (for --exchange-long-token)")
    parser.add_argument("--page-id", help="Optional target Page ID (for --exchange-long-token)")
    parser.add_argument("--save", action="store_true", help="Save permanent token to .env.facebook")

    args = parser.parse_args()
    env = load_env()

    if args.check:
        cmd_check(env)
        return

    if args.exchange_long_token:
        if not (args.app_id and args.app_secret and args.user_token):
            raise SystemExit("Se requieren --app-id, --app-secret y --user-token.")
        cmd_exchange_long_token(args.app_id, args.app_secret, args.user_token, args.page_id, args.save)
        return

    if not args.slug:
        raise SystemExit("Se requiere --slug para --photo o --reel.")

    caption = args.caption or ""
    if args.caption_file:
        caption = Path(args.caption_file).resolve().read_text(encoding="utf-8").strip()
    if not caption:
        raise SystemExit("Se requiere --caption o --caption-file.")

    link = args.link or f"https://boostf1.com/articulo/{args.slug}"
    first_comment = not args.no_first_comment

    if args.photo:
        if not args.image:
            raise SystemExit("Se requiere --image para --photo.")
        cmd_publish_photo(env, args.slug, Path(args.image).resolve(), caption, link, first_comment, args.force)
    elif args.reel:
        if not args.video:
            raise SystemExit("Se requiere --video para --reel.")
        cmd_publish_reel(env, args.slug, Path(args.video).resolve(), caption, link, first_comment, args.force)


if __name__ == "__main__":
    main()
