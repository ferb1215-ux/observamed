#!/usr/bin/env python3
"""Build an AEO review package for the Observamed static site.

The source tree stays in preview/noindex form. This script copies it to a
separate output directory, then applies either the current preview blocking
rules or production-ready metadata using an explicit canonical site URL.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import shutil
from pathlib import Path


DEFAULT_SOURCE = Path(__import__("os").environ.get("OBS_ROOT") or Path(__file__).resolve().parent.parent) / "prototipo"
DEFAULT_PROJECT = DEFAULT_SOURCE.parent
TRAINING_BLOCKED = ("GPTBot", "Google-Extended")
ORG_DISPLAY = "Fundaci\u00f3n Observamed STAR"
AUTHOR_PERSON = "\u00d3scar Iv\u00e1n And\u00eda Salazar"
NETLIFY_CANDIDATE = "https://jazzy-malasada-956fbc.netlify.app"


def clean_url(value: str) -> str:
    value = value.strip().rstrip("/")
    if not re.match(r"^https://[^/]+", value):
        raise SystemExit("--site-url debe ser una URL https absoluta, por ejemplo "
                         f"{NETLIFY_CANDIDATE}")
    return value


def rel_posix(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def canonical_for(rel: str, site_url: str) -> str:
    if rel == "index.html":
        return site_url + "/"
    if rel.endswith("/index.html"):
        return site_url + "/" + rel[:-10]
    return site_url + "/" + rel


def read_editions(project_root: Path) -> dict[str, dict]:
    path = project_root / "agentes" / "ediciones.json"
    editions = json.loads(path.read_text(encoding="utf-8"))["ediciones"]
    by_path: dict[str, dict] = {}
    for ed in editions:
        url = ed.get("url", "")
        if not url:
            continue
        if url.startswith("../"):
            rel = url[3:]
        else:
            rel = "boletines/" + url
        by_path[rel] = ed
        stem = Path(rel).stem
        for i in range(1, 100):
            by_path[f"boletines/{stem}-{i}.html"] = ed
    return by_path


def strip_tags(value: str) -> str:
    value = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", value)
    value = re.sub(r"(?s)<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def find_first(pattern: str, text: str, flags: int = re.I | re.S) -> str:
    match = re.search(pattern, text, flags)
    return strip_tags(match.group(1)) if match else ""


def page_title(text: str, fallback: str) -> str:
    h1 = find_first(r"<h1[^>]*>(.*?)</h1>", text)
    if h1:
        return h1
    title = find_first(r"<title[^>]*>(.*?)</title>", text)
    return title.replace(" \u2014 Observamed STAR", "").strip() or fallback


def page_description(text: str, ed: dict | None = None) -> str:
    meta = re.search(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)["\']', text, re.I)
    if meta:
        return html.unescape(meta.group(1)).strip()
    if ed and ed.get("resumen"):
        return strip_tags(ed["resumen"])[:300]
    lead = find_first(r'<p\s+class=["\']lead["\'][^>]*>(.*?)</p>', text)
    if lead:
        return lead[:300]
    p = find_first(r"<p[^>]*>(.*?)</p>", text)
    return p[:300]


def visible_author(text: str) -> tuple[str, str]:
    author_line = find_first(r'<div\s+class=["\']autor["\'][^>]*>(.*?)</div>', text)
    if "Oscar" in normalize(author_line) or "Andia" in normalize(author_line):
        return "Person", AUTHOR_PERSON
    meta = re.search(r'<meta\s+name=["\']author["\']\s+content=["\']([^"\']+)["\']', text, re.I)
    if meta:
        return "Organization", html.unescape(meta.group(1)).strip()
    return "Organization", ORG_DISPLAY


def normalize(value: str) -> str:
    repl = str.maketrans("\u00c1\u00c9\u00cd\u00d3\u00da\u00dc\u00d1\u00e1\u00e9\u00ed\u00f3\u00fa\u00fc\u00f1", "AEIOUUNaeiouun")
    return value.translate(repl)


def classify(rel: str, text: str) -> tuple[bool, str, list[str]]:
    lower = normalize(strip_tags(text)).lower()
    markers: list[str] = []
    if rel == "404.html" or "pagina no encontrada" in lower:
        return False, "exclude:404", markers
    if rel == "plataforma.html" or "http-equiv=\"refresh\"" in text.lower():
        return False, "exclude:external-redirect", markers
    if re.search(r"\b(borrador|draft|demo)\b", lower):
        markers.append("draft/demo marker")
    if "precio de ejemplo" in lower or "precios de ejemplo" in lower or "inventados" in lower:
        markers.append("example-price marker")
    if "requieren verificacion" in lower or "validacion:" in lower or "anomalia" in lower or "\u26a0" in text:
        markers.append("validation/warning marker")
    if any(m in markers for m in ("draft/demo marker", "example-price marker")):
        return False, "exclude:unapproved-demo-or-draft", markers
    return True, "indexable:content", markers


def replace_or_insert_head(text: str, snippet: str, key_pattern: str) -> str:
    if re.search(key_pattern, text, re.I):
        return re.sub(key_pattern, snippet, text, count=1, flags=re.I)
    return text.replace("<head>", "<head>\n" + snippet, 1)


def set_meta_robots(text: str, content: str | None) -> str:
    pattern = r'\n?<meta\s+name=["\']robots["\']\s+content=["\'][^"\']*["\']\s*/?>'
    text = re.sub(pattern, "", text, count=1, flags=re.I)
    if content:
        return text.replace("<head>", f'<head>\n<meta name="robots" content="{content}"/>', 1)
    return text


def set_canonical(text: str, url: str) -> str:
    snippet = f'<link rel="canonical" href="{html.escape(url, quote=True)}"/>'
    pattern = r'<link\s+rel=["\']canonical["\']\s+href=["\'][^"\']+["\']\s*/?>'
    return replace_or_insert_head(text, snippet, pattern)


def set_og_url(text: str, url: str) -> str:
    snippet = f'<meta property="og:url" content="{html.escape(url, quote=True)}"/>'
    pattern = r'<meta\s+property=["\']og:url["\']\s+content=["\'][^"\']+["\']\s*/?>'
    return replace_or_insert_head(text, snippet, pattern)


def set_meta_description(text: str, description: str) -> str:
    if not description:
        return text
    snippet = f'<meta name="description" content="{html.escape(description, quote=True)}"/>'
    pattern = r'<meta\s+name=["\']description["\']\s+content=["\'][^"\']*["\']\s*/?>'
    return replace_or_insert_head(text, snippet, pattern)


def remove_existing_jsonld(text: str) -> str:
    return re.sub(r'\n?<script\s+type=["\']application/ld\+json["\'][^>]*>.*?</script>',
                  "", text, flags=re.I | re.S)


def visible_faq_entities(text: str) -> list[dict]:
    section = re.search(r'<section[^>]+id=["\']faq["\'][^>]*>(.*?)</section>', text, re.I | re.S)
    if not section:
        return []
    entities = []
    for details in re.finditer(r"<details[^>]*>(.*?)</details>", section.group(1), re.I | re.S):
        block = details.group(1)
        q = find_first(r"<summary[^>]*>(.*?)</summary>", block)
        a = find_first(r'<div\s+class=["\']r["\'][^>]*>(.*?)</div>', block)
        if q and a:
            entities.append({
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            })
    return entities


def graph_for(rel: str, text: str, url: str, ed: dict | None) -> list[dict]:
    title = page_title(text, Path(rel).stem)
    description = page_description(text, ed)
    author_type, author_name = visible_author(text)
    base = {
        "@id": url + "#webpage",
        "url": url,
        "name": title,
        "inLanguage": "es-CO",
    }
    if description:
        base["description"] = description
    publisher = {
        "@type": "Organization",
        "@id": url.split("/", 3)[0] + "//" + url.split("/", 3)[2] + "/#organization",
        "name": ORG_DISPLAY,
        "url": url.split("/", 3)[0] + "//" + url.split("/", 3)[2] + "/",
    }
    graph: list[dict] = []
    if rel == "index.html":
        graph.append({
            "@type": "Organization",
            "@id": publisher["@id"],
            "name": ORG_DISPLAY,
            "url": publisher["url"],
        })
        graph.append({
            "@type": "WebSite",
            "@id": publisher["url"] + "#website",
            "url": publisher["url"],
            "name": "Observamed STAR",
            "publisher": {"@id": publisher["@id"]},
            "inLanguage": "es-CO",
        })
        graph.append({"@type": "WebPage", **base, "isPartOf": {"@id": publisher["url"] + "#website"}})
    elif rel == "buscador.html":
        graph.append({"@type": "WebPage", **base, "publisher": publisher})
        faqs = visible_faq_entities(text)
        if faqs:
            graph.append({"@type": "FAQPage", "@id": url + "#faq", "url": url + "#faq",
                          "mainEntity": faqs, "inLanguage": "es-CO"})
    elif rel == "glosario.html":
        graph.append({"@type": "DefinedTermSet", **base, "publisher": publisher})
    elif rel == "boletines/index.html":
        graph.append({"@type": "CollectionPage", **base, "publisher": publisher})
    elif rel.startswith("boletines/") or rel.startswith("boletin"):
        article = {
            "@type": "NewsArticle",
            "@id": url + "#article",
            "mainEntityOfPage": {"@id": url + "#webpage"},
            "url": url,
            "headline": title,
            "inLanguage": "es-CO",
            "author": {"@type": author_type, "name": author_name},
            "publisher": publisher,
            "isPartOf": {
                "@type": "Periodical",
                "name": "Bolet\u00edn Inform\u00e1tica y Salud y del Consumidor de Medicamentos",
                "issn": "0121-4675",
            },
        }
        if description:
            article["description"] = description
        if ed and re.match(r"^\d{4}-\d{2}-\d{2}$", str(ed.get("orden", ""))):
            article["datePublished"] = ed["orden"]
            article["dateModified"] = ed["orden"]
        graph.append({"@type": "WebPage", **base, "publisher": publisher})
        graph.append(article)
    else:
        graph.append({"@type": "WebPage", **base, "publisher": publisher})
    return graph


def insert_jsonld(text: str, graph: list[dict]) -> str:
    text = remove_existing_jsonld(text)
    if not graph:
        return text
    data = {"@context": "https://schema.org", "@graph": graph}
    script = '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "</script>"
    return text.replace("</head>", script + "\n</head>", 1)


def write_robots(out_root: Path, site_url: str, mode: str) -> None:
    if mode == "preview":
        text = ("# PREVIEW de Observamed STAR. Mantiene bloqueo de indexacion.\n"
                "User-agent: *\nDisallow: /\n")
    else:
        blocks = [f"User-agent: {bot}\nDisallow: /\n" for bot in TRAINING_BLOCKED]
        blocks.append("User-agent: *\nAllow: /\n")
        blocks.append(f"Sitemap: {site_url}/sitemap.xml\n")
        text = "\n".join(blocks)
    (out_root / "robots.txt").write_text(text, encoding="utf-8")


def write_headers(out_root: Path, mode: str) -> None:
    lines = [
        "/*",
        "  X-Frame-Options: SAMEORIGIN",
        "  X-Content-Type-Options: nosniff",
        "  Referrer-Policy: strict-origin-when-cross-origin",
    ]
    if mode == "preview":
        lines.append("  X-Robots-Tag: noindex, nofollow")
    (out_root / "_headers").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_sitemap(out_root: Path, urls: list[str]) -> None:
    body = "\n".join(
        "  <url><loc>" + html.escape(url, quote=False) + "</loc></url>" for url in sorted(urls)
    )
    text = '<?xml version="1.0" encoding="UTF-8"?>\n'
    text += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    text += body + "\n</urlset>\n"
    (out_root / "sitemap.xml").write_text(text, encoding="utf-8")


def build_report(rows: list[dict], out_root: Path, mode: str, site_url: str, sitemap_urls: list[str]) -> None:
    editions_path = DEFAULT_PROJECT / "agentes" / "ediciones.json"
    alert_rows: list[tuple[str, int, str]] = []
    if editions_path.exists():
        for ed in json.loads(editions_path.read_text(encoding="utf-8"))["ediciones"]:
            alert_count = int(ed.get("alertas") or 0)
            if alert_count:
                url = ed.get("url", "")
                rel = url[3:] if url.startswith("../") else "boletines/" + url
                alert_rows.append((rel, alert_count, ed.get("titulo", ed.get("id", ""))))
    counts: dict[str, int] = {}
    marker_counts: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
        for marker in row["markers"]:
            marker_counts[marker] = marker_counts.get(marker, 0) + 1
    lines = [
        "# Observamed AEO review",
        "",
        f"- Mode: `{mode}`",
        f"- Canonical candidate: `{site_url}`",
        f"- Generated: `{dt.datetime.utcnow().replace(microsecond=0).isoformat()}Z`",
        f"- Sitemap URLs: `{len(sitemap_urls)}`",
        "- This is a review package, not publication approval.",
        "- Public deployment still requires medical/editorial approval and a final canonical domain decision.",
        "",
        "## Classification",
    ]
    for key in sorted(counts):
        lines.append(f"- `{key}`: {counts[key]}")
    lines.extend(["", "## Markers"])
    if marker_counts:
        for key in sorted(marker_counts):
            lines.append(f"- `{key}`: {marker_counts[key]}")
    else:
        lines.append("- None")
    lines.extend(["", "## Excluded"])
    excluded = [r for r in rows if not r["indexable"]]
    if excluded:
        for row in excluded:
            lines.append(f"- `{row['path']}`: {row['status']}")
    else:
        lines.append("- None")
    lines.extend(["", "## Validation or warning markers kept indexable"])
    warned = [r for r in rows if r["indexable"] and r["markers"]]
    if warned:
        for row in warned[:80]:
            lines.append(f"- `{row['path']}`: {', '.join(row['markers'])}")
        if len(warned) > 80:
            lines.append(f"- ... {len(warned) - 80} more")
    else:
        lines.append("- None")
    lines.extend(["", "## Editorial Alerts From ediciones.json"])
    if alert_rows:
        total_alerts = sum(count for _, count, _ in alert_rows)
        lines.append(f"- Total alertas: {total_alerts}")
        lines.append("- These pages remain in the production review package when otherwise indexable; approval is a medical/editorial decision, not an AEO decision.")
        for rel, count, title in alert_rows:
            lines.append(f"- `{rel}`: {count} alertas - {title}")
    else:
        lines.append("- None")
    (out_root.parent / "AEO-REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_root.parent / "NO-PUBLICAR-SIN-APROBACION.txt").write_text(
        "Este paquete AEO es para revision local. No publicar ni subir a Netlify hasta "
        "confirmar dominio canonico, aprobacion medica/editorial e indexacion final.\n"
        "El root publicable es la carpeta sitio/; este aviso y AEO-REPORT.md quedan "
        "fuera de sitio/.\n",
        encoding="utf-8",
    )


def build(args: argparse.Namespace) -> None:
    source = args.source.resolve()
    project = args.project.resolve()
    out = args.out.resolve()
    site_url = clean_url(args.site_url)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(source, out)
    editions = read_editions(project)
    rows: list[dict] = []
    sitemap_urls: list[str] = []
    for path in sorted(out.rglob("*.html")):
        rel = rel_posix(path, out)
        text = path.read_text(encoding="utf-8")
        indexable, status, markers = classify(rel, text)
        url = canonical_for(rel, site_url)
        ed = editions.get(rel)
        if args.mode == "production" and indexable:
            text = set_meta_robots(text, None)
            sitemap_urls.append(url)
        else:
            text = set_meta_robots(text, "noindex, nofollow")
        if indexable or rel == "buscador.html":
            text = set_canonical(text, url)
            text = set_og_url(text, url)
            text = set_meta_description(text, page_description(text, ed))
            text = insert_jsonld(text, graph_for(rel, text, url, ed))
        else:
            text = remove_existing_jsonld(text)
        path.write_text(text, encoding="utf-8")
        rows.append({"path": rel, "indexable": indexable, "status": status, "markers": markers})
    write_robots(out, site_url, args.mode)
    write_headers(out, args.mode)
    if args.mode == "production":
        write_sitemap(out, sitemap_urls)
    build_report(rows, out, args.mode, site_url, sitemap_urls)
    print(f"AEO package ready: {out}")
    print(f"Mode: {args.mode} - sitemap URLs: {len(sitemap_urls)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build an Observamed AEO review package.")
    parser.add_argument("--mode", choices=["preview", "production"], required=True)
    parser.add_argument("--site-url", required=True,
                        help=f"Canonical https URL. Current verified candidate: {NETLIFY_CANDIDATE}")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--project", type=Path, default=DEFAULT_PROJECT)
    parser.add_argument("--out", type=Path, required=True)
    build(parser.parse_args())


if __name__ == "__main__":
    main()
