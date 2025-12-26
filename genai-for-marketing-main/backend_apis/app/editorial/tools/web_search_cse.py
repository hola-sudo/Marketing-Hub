from __future__ import annotations
import os
from typing import List, Dict, Any
import httpx

CSE_ENDPOINT = "https://www.googleapis.com/customsearch/v1"

class CSEConfigMissing(Exception):
    pass

async def search_cse(query: str, num: int = 5) -> List[Dict[str, Any]]:
    """
    Perform a Google Programmable Search (CSE) query.
    Requires env vars: CSE_API_KEY, CSE_CX
    Returns a list of {title, link, snippet}.
    """
    api_key = os.getenv("CSE_API_KEY")
    cx = os.getenv("CSE_CX")
    if not api_key or not cx:
        raise CSEConfigMissing("CSE_API_KEY or CSE_CX not configured")
    params = {"key": api_key, "cx": cx, "q": query, "num": max(1, min(num, 10))}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(CSE_ENDPOINT, params=params)
        r.raise_for_status()
        data = r.json()
        items = data.get("items", [])
        results: List[Dict[str, Any]] = []
        for it in items:
            results.append({
                "title": it.get("title"),
                "link": it.get("link"),
                "snippet": it.get("snippet"),
            })
        return results
