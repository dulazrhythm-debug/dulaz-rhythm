import json, re, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

HANDLE = "dulazrhythm"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; DulazRhythmSite/1.0)"}

def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

# Resolve the permanent channel ID from the public handle page.
html = get(f"https://www.youtube.com/@{HANDLE}").decode("utf-8", "replace")
match = re.search(r'"channelId"\s*:\s*"(UC[\w-]{22})"', html)
if not match:
    match = re.search(r'<meta itemprop="channelId" content="(UC[\w-]{22})"', html)
if not match:
    match = re.search(r'"externalId"\s*:\s*"(UC[\w-]{22})"', html)
if not match:
    raise RuntimeError("Could not resolve YouTube channel ID for @dulazrhythm")
channel_id = match.group(1)
xml_data = get(f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}")
root = ET.fromstring(xml_data)
ns = {"atom":"http://www.w3.org/2005/Atom", "yt":"http://www.youtube.com/xml/schemas/2015"}
items=[]
for entry in root.findall("atom:entry", ns):
    video_id = entry.findtext("yt:videoId", default="", namespaces=ns)
    title = entry.findtext("atom:title", default="Untitled", namespaces=ns)
    published = entry.findtext("atom:published", default="", namespaces=ns)
    if not video_id: continue
    date_label = ""
    if published:
        try: date_label = datetime.fromisoformat(published.replace("Z", "+00:00")).strftime("%b %Y")
        except ValueError: pass
    items.append({
        "id": video_id,
        "title": title,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "thumbnail": f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
        "published": date_label
    })
with open("data/videos.json", "w", encoding="utf-8") as f:
    json.dump({"channel":"@dulazrhythm", "updated":datetime.now(timezone.utc).isoformat(), "items":items}, f, ensure_ascii=False, indent=2)
print(f"Updated {len(items)} uploads for {channel_id}")
