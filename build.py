#!/usr/bin/env python3
"""Render Lilt's public site as static files using the Python standard library."""
from argparse import ArgumentParser
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from shutil import copytree
from string import Template
from urllib.parse import urljoin, urlsplit
from xml.sax.saxutils import escape as xml_escape


ROOT = Path(__file__).resolve().parent
PAGES = {
    "": ("Lilt — On-device dictation and meeting notes",
         "Speak freely and keep the words. Lilt turns dictation and meetings into text on your device."),
    "privacy": ("Privacy Policy — Lilt",
                "How Lilt handles recordings, transcripts, model downloads, permissions, and support requests."),
    "support": ("Support — Lilt",
                "Help with Lilt setup, dictation, meeting recordings, downloads, and permissions."),
    "data-deletion": ("Privacy Choices & Data Deletion — Lilt",
                      "Manage and delete your local dictation history, meeting recordings, and personal dictionary."),
}


def https_url(value):
    url = urlsplit(value)
    return url.scheme == "https" and url.hostname and not url.username and not url.password


def download_links(downloads, label):
    names = {
        "mac_direct": "Download for Mac",
        "mac_store": "Mac App Store",
        "ios_store": "App Store",
        "play_store": "Google Play",
    }
    links = []
    for key in label:
        if url := downloads[key]:
            links.append(f'<a class="platform-link" href="{escape(url)}">{names[key]} <span aria-hidden="true">↗</span></a>')
    if not links:
        return '<span class="platform-status">Release in preparation</span>'
    return '<div class="platform-links">' + "".join(links) + "</div>"


def render(config, output, preview):
    base_url = config["site_url"].rstrip("/") + "/"
    if not https_url(base_url) or urlsplit(base_url).query or urlsplit(base_url).fragment:
        raise ValueError("site_url must be a public HTTPS base URL without a query or fragment")
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", config["support_email"]):
        raise ValueError("support_email must be a valid public contact address")
    effective = date.fromisoformat(config["policy_date"])
    publisher = config["publisher"].strip()
    if not publisher:
        raise ValueError("publisher must name the app or its store publisher")
    downloads = config["downloads"]
    if any(url and not https_url(url) for url in downloads.values()):
        raise ValueError("download links must use HTTPS")

    copytree(ROOT / "assets", output / "assets", dirs_exist_ok=True)
    layout = Template((ROOT / "templates" / "layout.html").read_text(encoding="utf-8"))
    for slug, (title, description) in PAGES.items():
        route = slug + "/" if slug else ""
        canonical = urljoin(base_url, route)
        context = {
            "root": "../" if slug else "./",
            "title": escape(title),
            "description": escape(description),
            "canonical": escape(canonical),
            "image_url": escape(urljoin(base_url, "assets/studio.webp")),
            "publisher": escape(publisher),
            "email": escape(config["support_email"]),
            "date": effective.isoformat(),
            "date_display": f"{effective:%B} {effective.day}, {effective.year}",
            "home_state": ' aria-current="page"' if not slug else "",
            "support_state": ' aria-current="page"' if slug == "support" else "",
            "privacy_state": ' aria-current="page"' if slug == "privacy" else "",
            "robots_meta": '<meta name="robots" content="noindex">' if preview else "",
            "mac_downloads": download_links(downloads, ("mac_direct", "mac_store")),
            "ios_downloads": download_links(downloads, ("ios_store",)),
            "android_downloads": download_links(downloads, ("play_store",)) if downloads["play_store"]
                else '<span class="platform-status">Planned</span>',
        }
        page = ROOT / "templates" / f"{slug or 'home'}.html"
        context["content"] = Template(page.read_text(encoding="utf-8")).substitute(context)
        target = output / slug / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(layout.substitute(context), encoding="utf-8")

    (output / ".nojekyll").touch()
    entries = "".join(
        f"  <url><loc>{xml_escape(urljoin(base_url, slug + '/' if slug else ''))}</loc></url>\n"
        for slug in PAGES
    )
    (output / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + entries + "</urlset>\n", encoding="utf-8")
    robots = "User-agent: *\nDisallow: /\n" if preview else (
        f"User-agent: *\nAllow: /\nSitemap: {urljoin(base_url, 'sitemap.xml')}\n")
    (output / "robots.txt").write_text(robots, encoding="utf-8")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "site.json")
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--site-url", help="Override the public base URL, including a project site path")
    parser.add_argument("--preview", action="store_true", help="Keep this build out of search results")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    if args.site_url:
        config["site_url"] = args.site_url
    render(config, args.output, args.preview)
    print(f"Built {len(PAGES)} pages in {args.output.resolve()}")


if __name__ == "__main__":
    main()
