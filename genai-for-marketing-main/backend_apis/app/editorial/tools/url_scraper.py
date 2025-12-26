from __future__ import annotations
from typing import Dict, Any, Optional
import httpx
import re

async def fetch_url(url: str) -> Dict[str, Any]:
    """
    Simple URL fetch + minimal text extraction.
    Avoids heavy parsing; strips tags and scripts.
    Returns {url, status, title, text}.
    """
    headers = {"User-Agent": "WeLaw-EditorialBot/1.0"}
    async with httpx.AsyncClient(timeout=20, headers=headers, follow_redirects=True) as client:
        r = await client.get(url)
        status = r.status_code
        content_type = r.headers.get("content-type", "")
        text = r.text
    # crude title
    m = re.search(r"<title>(.*?)</title>", text, flags=re.I|re.S)
    title = m.group(1).strip() if m else None
    # remove scripts/styles and tags
    text = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    # collapse whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return {"url": url, "status": status, "title": title, "text": text[:10000]}
