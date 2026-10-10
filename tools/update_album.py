"""Refresh album.html with the photos currently in the public Google Drive folder.

Usage: python3 tools/update_album.py
"""
import json
import pathlib
import re
import urllib.request

FOLDER_ID = "1WCjyy9dP_nc8wWAam8vYMOasCGX1A-nr"
PAGE = pathlib.Path(__file__).resolve().parent.parent / "album.html"

html = urllib.request.urlopen(
    f"https://drive.google.com/embeddedfolderview?id={FOLDER_ID}", timeout=30
).read().decode("utf-8")

# Each entry: <a href=".../file/d/ID/view..."> ... flip-entry-title">NAME<
entries = re.findall(r'/file/d/([A-Za-z0-9_-]+)/view.*?flip-entry-title">([^<]*)<', html, re.S)
image_ext = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic")
ids = []
for file_id, name in entries:
    if name.lower().endswith(image_ext) and file_id not in ids:
        ids.append(file_id)

page = PAGE.read_text(encoding="utf-8")
new_page, n = re.subn(
    r'(<script id="album-photos" type="application/json">\n).*?(\n  </script>)',
    lambda m: m.group(1) + json.dumps(ids) + m.group(2),
    page,
    flags=re.S,
)
if n != 1:
    raise SystemExit("Could not find the photo list in album.html")
PAGE.write_text(new_page, encoding="utf-8")
print(f"album.html now lists {len(ids)} photo(s)")
