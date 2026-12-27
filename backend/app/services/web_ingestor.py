"""
Safe Web & Prototype URL Ingestor for SEED SPECTROMETER.
Fetches startup websites and prototype URLs with SSRF protection,
extracts structured HTML metadata, headings, and body content.
"""

import ipaddress
import socket
from typing import Any, Dict, List
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup


class UnsafeURLError(ValueError):
    """Raised when a URL fails scheme or SSRF safety validation."""


def validate_public_url(raw_url: str) -> str:
    """Validate that a URL uses http(s) and does not point to private/loopback networks."""
    url = (raw_url or "").strip()
    if not url:
        raise UnsafeURLError("URL cannot be empty")
    if "://" not in url:
        url = "https://" + url

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise UnsafeURLError(f"Unsupported URL scheme: {parsed.scheme}")
    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        raise UnsafeURLError("URL is missing a valid hostname")

    if hostname in {"localhost", "0.0.0.0"} or hostname.endswith((".local", ".internal", ".localhost")):
        raise UnsafeURLError(f"Blocked internal hostname: {hostname}")

    # Check literal IP addresses first
    try:
        ip = ipaddress.ip_address(hostname)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
            raise UnsafeURLError(f"Blocked non-public IP address: {hostname}")
    except ValueError:
        # Resolve DNS and check all returned IPs
        try:
            infos = socket.getaddrinfo(hostname, None)
            for info in infos:
                addr = info[4][0]
                ip = ipaddress.ip_address(addr)
                if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
                    raise UnsafeURLError(f"Blocked host resolving to private/internal IP: {hostname}")
        except socket.gaierror:
            # Allow graceful fetch failure downstream if DNS fails
            pass

    return url


def detect_prototype_platform(url: str, html_text: str = "") -> str:
    lower_url = url.lower()
    if "figma.com" in lower_url:
        return "Figma Prototype"
    if "framer." in lower_url:
        return "Framer Interactive Site"
    if "webflow." in lower_url:
        return "Webflow App"
    if "vercel.app" in lower_url:
        return "Vercel Web App"
    if "netlify.app" in lower_url:
        return "Netlify Web App"
    if "streamlit.app" in lower_url:
        return "Streamlit AI/Data Demo"
    if "huggingface.co/spaces" in lower_url or "hf.space" in lower_url:
        return "Hugging Face Space"
    if "github.io" in lower_url or "github.com" in lower_url:
        return "GitHub Demo / Repo"
    if "bubbleapps.io" in lower_url:
        return "Bubble No-Code App"
    if "replit." in lower_url:
        return "Replit Prototype"
    if "react" in html_text.lower() or "__next" in html_text.lower() or "vite" in html_text.lower():
        return "Modern SPA Web Application"
    return "Web Prototype / Live Demo"


def fetch_url_content(raw_url: str, kind: str = "website") -> Dict[str, Any]:
    """
    Safely fetch and parse a startup website or prototype URL.
    Returns structured metadata + extracted text, or graceful error details.
    """
    try:
        url = validate_public_url(raw_url)
    except UnsafeURLError as exc:
        return {
            "url": raw_url,
            "kind": kind,
            "status": "blocked",
            "error": str(exc),
            "title": "",
            "description": "",
            "headings": [],
            "text_excerpt": "",
            "platform": detect_prototype_platform(raw_url) if kind == "prototype" else "Website",
        }

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }

    try:
        with httpx.Client(timeout=12.0, follow_redirects=True, max_redirects=3) as client:
            resp = client.get(url, headers=headers)
            content_type = resp.headers.get("content-type", "").lower()
            raw_text = resp.text[:500_000] if "text" in content_type or "html" in content_type or "json" in content_type else ""
    except Exception as exc:
        return {
            "url": url,
            "kind": kind,
            "status": "unreachable",
            "error": f"Could not fetch URL: {str(exc)}",
            "title": "",
            "description": "",
            "headings": [],
            "text_excerpt": "",
            "platform": detect_prototype_platform(url) if kind == "prototype" else "Website",
        }

    if resp.status_code >= 400:
        return {
            "url": url,
            "kind": kind,
            "status": "http_error",
            "http_status": resp.status_code,
            "error": f"HTTP {resp.status_code} returned by target URL",
            "title": "",
            "description": "",
            "headings": [],
            "text_excerpt": "",
            "platform": detect_prototype_platform(url, raw_text) if kind == "prototype" else "Website",
        }

    soup = BeautifulSoup(raw_text, "lxml") if raw_text else BeautifulSoup("", "lxml")
    title = soup.title.string.strip() if soup.title and soup.title.string else ""

    description = ""
    for meta_name in ("description", "og:description", "twitter:description"):
        tag = soup.find("meta", attrs={"name": meta_name}) or soup.find("meta", attrs={"property": meta_name})
        if tag and tag.get("content"):
            description = str(tag.get("content")).strip()
            break

    headings: List[str] = []
    for tag in soup.find_all(["h1", "h2", "h3"]):
        txt = " ".join(tag.get_text(" ", strip=True).split())
        if txt and txt not in headings:
            headings.append(txt[:160])
        if len(headings) >= 20:
            break

    for noisy in soup(["script", "style", "noscript", "svg"]):
        noisy.decompose()

    body_text = " ".join(soup.get_text(" ", strip=True).split())
    text_excerpt = body_text[:10000]

    platform = detect_prototype_platform(url, raw_text) if kind == "prototype" else "Website"

    return {
        "url": str(resp.url),
        "kind": kind,
        "status": "fetched",
        "http_status": resp.status_code,
        "title": title[:200],
        "description": description[:500],
        "headings": headings,
        "text_excerpt": text_excerpt,
        "platform": platform,
        "has_forms": bool(soup.find("form")),
        "has_pricing_signals": any(w in body_text.lower() for w in ("pricing", "plans", "per month", "/mo", "enterprise")),
    }
