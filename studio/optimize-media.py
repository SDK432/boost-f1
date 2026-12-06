#!/usr/bin/env python3
"""
Boost F1 Media Optimizer
- Converts generated 16:9 web cover -> public/articles/<slug>/cover.webp (1280x720, Google Discover ready)
- Converts generated 3:4 Facebook poster -> social-assets/<slug>/facebook-3x4.jpg (1080x1440, crisp progressive JPEG)
- Optionally updates content/articles/<slug>.json to point coverImage to /articles/<slug>/cover.webp
"""

import argparse
import json
from pathlib import Path
from PIL import Image, ImageOps

REPO_ROOT = Path(__file__).resolve().parent.parent


def fit_and_save(src_path: Path, dest_path: Path, size: tuple[int, int], fmt: str, quality: int) -> dict:
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src_path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        fitted = ImageOps.fit(img, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        save_kwargs = {"quality": quality}
        if fmt == "WEBP":
            save_kwargs["method"] = 6
        elif fmt == "JPEG":
            save_kwargs["optimize"] = True
            save_kwargs["progressive"] = True
        fitted.save(dest_path, format=fmt, **save_kwargs)

    size_kb = round(dest_path.stat().st_size / 1024, 1)
    return {
        "path": str(dest_path),
        "width": size[0],
        "height": size[1],
        "format": fmt,
        "size_kb": size_kb,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Optimize Boost F1 web covers and Facebook posters.")
    parser.add_argument("--slug", required=True, help="Article slug (matches content/articles/<slug>.json)")
    parser.add_argument("--cover", help="Path to generated 16:9 web cover image")
    parser.add_argument("--poster", help="Path to generated 3:4 Facebook poster image")
    parser.add_argument("--update-json", action="store_true", help="Update article JSON coverImage to /articles/<slug>/cover.webp")
    parser.add_argument("--remove-old-jpg", action="store_true", help="Remove old cover.jpg after writing cover.webp")
    args = parser.parse_args()

    result = {"slug": args.slug, "outputs": {}}

    if args.cover:
        cover_src = Path(args.cover).resolve()
        cover_dest = REPO_ROOT / "public" / "articles" / args.slug / "cover.webp"
        result["outputs"]["web_cover"] = fit_and_save(cover_src, cover_dest, (1280, 720), "WEBP", quality=86)

        if args.remove_old_jpg:
            old_jpg = REPO_ROOT / "public" / "articles" / args.slug / "cover.jpg"
            if old_jpg.exists():
                old_jpg.unlink()
                result["removed_old_cover_jpg"] = str(old_jpg)

        if args.update_json:
            json_path = REPO_ROOT / "content" / "articles" / f"{args.slug}.json"
            if json_path.exists():
                data = json.loads(json_path.read_text(encoding="utf-8"))
                data["coverImage"] = f"/articles/{args.slug}/cover.webp"
                json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                result["updated_json"] = str(json_path)

    if args.poster:
        poster_src = Path(args.poster).resolve()
        poster_dest = REPO_ROOT / "social-assets" / args.slug / "facebook-3x4.jpg"
        result["outputs"]["facebook_poster"] = fit_and_save(poster_src, poster_dest, (1080, 1440), "JPEG", quality=92)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
