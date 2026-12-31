#!/usr/bin/env python3
"""Tạo posts/index.json (và sitemap.xml) từ các file posts/*.md.

Dùng: python3 tools/build_posts.py
Mỗi bài là posts/<slug>.md, đầu file có khối thông tin giữa hai dòng ---:
  title, slug, category, summary, publish_at (ví dụ 2027-01-02T07:00:00+07:00), cover (tùy chọn)
Bản nháp để trong thư mục _drafts/ (không được web phục vụ và không vào index).
"""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://gocthietke.github.io"
CATEGORIES = {"nha-cua", "vat-lieu", "gia-dung", "cong-nghe", "review", "kien-thuc"}
REQUIRED = ["title", "slug", "category", "summary", "publish_at"]


def parse(path):
    text = path.read_text(encoding="utf8").lstrip("\ufeff")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        raise ValueError(f"{path.name}: thiếu khối thông tin ở đầu file")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.lstrip().startswith("#"):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    for k in REQUIRED:
        if not meta.get(k):
            raise ValueError(f"{path.name}: thiếu trường '{k}'")
    if meta["slug"] != path.stem:
        raise ValueError(f"{path.name}: slug '{meta['slug']}' phải trùng tên file")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["slug"]):
        raise ValueError(f"{path.name}: slug chỉ gồm chữ thường không dấu, số và dấu gạch ngang")
    if meta["category"] not in CATEGORIES:
        raise ValueError(f"{path.name}: chuyên mục không hợp lệ: {meta['category']}")
    meta["publish_at"] = datetime.fromisoformat(meta["publish_at"]).isoformat()
    if datetime.fromisoformat(meta["publish_at"]).tzinfo is None:
        raise ValueError(f"{path.name}: publish_at phải có múi giờ, ví dụ +07:00")
    body = text[m.end():].strip()
    if "[Chuyện của bạn" in body or "[Chuyen cua ban" in body:
        raise ValueError(f"{path.name}: còn chỗ trống [Chuyện của bạn], chưa được đưa vào bài đăng")
    return meta


def main():
    items = []
    for p in sorted((ROOT / "posts").glob("*.md")):
        items.append(parse(p))
    slugs = [i["slug"] for i in items]
    if len(slugs) != len(set(slugs)):
        raise ValueError("Có slug trùng nhau")
    items.sort(key=lambda i: i["publish_at"], reverse=True)
    keep = ("title", "slug", "category", "summary", "publish_at", "cover", "meta_title", "meta_description")
    out = [{k: i[k] for k in keep if k in i} for i in items]
    (ROOT / "posts" / "index.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf8")

    now = datetime.now(timezone.utc)
    live = [i for i in items if datetime.fromisoformat(i["publish_at"]) <= now]
    urls = [SITE + "/"] + [f"{SITE}/post.html?slug={i['slug']}" for i in live] + [SITE + "/affiliate-disclosure.html"]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "\n".join(f"  <url><loc>{u}</loc></url>" for u in urls) + "\n</urlset>\n"
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf8")
    print(f"{len(items)} bài trong index, {len(live)} bài đã đến giờ đăng vào sitemap")


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        print("LỖI:", e)
        sys.exit(1)
