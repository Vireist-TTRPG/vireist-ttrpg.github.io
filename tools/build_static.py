# -*- coding: utf-8 -*-
"""Статическая сборка каталога materials.vireist.ru.

Читает data/projects.json, заполняет index.html между маркерами BUILD,
генерирует sitemap.xml, robots.txt и llms.txt.
Запуск: py tools/build_static.py
"""
import json
import re
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://materials.vireist.ru"

STATUS = {
    "active":   ("Активен", ""),
    "beta":     ("Бета", "tag-beta"),
    "in-dev":   ("В разработке", "tag-warn"),
    "archived": ("В архиве", ""),
    "planned":  ("Запланирован", ""),
}

def e(v):
    return escape(str(v), quote=True)

def abs_url(u):
    return SITE + u if u.startswith("/") else u

def card_html(p, cat):
    label, cls = STATUS.get(p.get("status", "active"), STATUS["active"])
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in p.get("tags", []))
    tags += f'<span class="tag {cls}">{e(label)}</span>'
    cover = (
        f'<div class="case-cover"><img src="{e(p["cover"])}" alt="Обложка материала {e(p["title"])}" loading="lazy"></div>'
        if p.get("cover") else '<div class="case-cover empty"></div>'
    )
    meta = [f'<span class="sys">{e(cat["title"])}</span>']
    if p.get("version"):
        meta.append("v" + e(p["version"]))
    if p.get("license"):
        lic = e(p["license"])
        meta.append(f'<a href="{e(p["licenseUrl"])}" rel="license">{lic}</a>' if p.get("licenseUrl") else lic)
    links = "".join(f'<a href="{e(l["url"])}">{e(l["label"])}</a>' for l in p.get("links", []))
    price = "paid" if p.get("status") in ("beta", "in-dev") else "free"
    return f"""<article class="case-card" data-category="{e(cat['id'])}">
    <div class="case-top">
        <span class="case-num">Материал № {e(p['num'])}</span>
        <span class="price {price}">{e(p['type'])}</span>
    </div>
    {cover}
    <div class="case-body">
        <h3><a class="case-link" href="{e(p['url'])}">{e(p['title'])}</a></h3>
        <p>{e(p['description'])}</p>
        <div class="meta">{' · '.join(meta)}</div>
        <div class="tags">{tags}</div>
        <div class="case-links">{links}</div>
    </div>
</article>"""

def fill(html, name, content):
    pattern = re.compile(rf"(<!--BUILD:{name}-->).*?(<!--/BUILD:{name}-->)", re.S)
    if not pattern.search(html):
        raise SystemExit(f"Маркер BUILD:{name} не найден в index.html")
    return pattern.sub(lambda m: m.group(1) + content + m.group(2), html)

def main():
    data = json.loads((ROOT / "data" / "projects.json").read_text(encoding="utf-8"))
    cfg, cats = data["config"], data["categories"]
    projects = [(p, c) for c in cats for p in c["projects"]]
    total = len(projects)
    active = sum(1 for p, _ in projects if p.get("status") in ("active", "beta"))

    index = (ROOT / "index.html").read_text(encoding="utf-8")
    index = fill(index, "overline", e(cfg["overline"]))
    index = fill(index, "hero-text", e(cfg["heroText"]))
    index = fill(index, "note", e(cfg.get("catalogNote", cfg["heroText"])))
    index = fill(index, "license-line", e(cfg["licenseNote"]))
    index = fill(index, "count", f"Всего материалов: {total}")
    index = fill(index, "stats",
                 f'<div class="stat"><b>{total}</b><span>материалов</span></div>'
                 f'<div class="stat"><b>{len(cats)}</b><span>категорий</span></div>'
                 f'<div class="stat"><b>{active}</b><span>активных</span></div>')
    chips = '<button class="chip active" data-category="all">Все</button>' + "".join(
        f'<button class="chip" data-category="{e(c["id"])}">{e(c["title"])} ({len(c["projects"])})</button>'
        for c in cats)
    index = fill(index, "chips", chips)
    index = fill(index, "catalog", "\n".join(card_html(p, c) for p, c in projects))

    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "name": "Vireist · Материалы", "url": SITE + "/", "inLanguage": "ru"},
        {"@type": "Person", "name": "Vireist", "url": "https://vireist.ru",
         "sameAs": ["https://github.com/Vireist", "https://t.me/vireist_nri"]},
        {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": {
                "@type": "CreativeWork", "name": p["title"], "url": abs_url(p["url"]),
                "description": p["description"],
                **({"version": p["version"]} if p.get("version") else {}),
                **({"license": p["licenseUrl"]} if p.get("licenseUrl") else {})}}
            for i, (p, _) in enumerate(projects)]},
    ]}
    index = fill(index, "jsonld",
                 '<script type="application/ld+json">' + json.dumps(graph, ensure_ascii=False) + "</script>")
    (ROOT / "index.html").write_text(index, encoding="utf-8")

    today = date.today().isoformat()
    urls = [SITE + "/"] + [abs_url(p["url"]) for p, _ in projects if p["url"].startswith("/")]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
    (ROOT / "sitemap.xml").write_text(sitemap + "</urlset>\n", encoding="utf-8")

    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")

    lines = ["# Vireist · Материалы", "", "> " + cfg["heroText"], "", "## Ресурсы", ""]
    for p, c in projects:
        extra = []
        if p.get("version"): extra.append("версия " + p["version"])
        if p.get("license"): extra.append("лицензия " + p["license"])
        suffix = (" (" + ", ".join(extra) + ")") if extra else ""
        lines.append(f'- [{p["title"]}]({abs_url(p["url"])}): {p["description"]}{suffix}')
    lines += ["", "## Связь", "", "- [vireist.ru](https://vireist.ru): сайт-визитка и каталог игр.", ""]
    (ROOT / "llms.txt").write_text("\n".join(lines), encoding="utf-8")

    print(f"Готово: {total} материалов, {len(cats)} категорий. Обновлены index.html, sitemap.xml, robots.txt, llms.txt")

if __name__ == "__main__":
    main()