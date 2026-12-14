"""Проверка внутренних ссылок, изображений и уникальности id в HTML сайта."""
from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.refs: list[str] = []
        self.images: list[str] = []
        self.inline_styles: list[str] = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ("id",):
            if key in attrs:
                self.ids.append(attrs[key])
        if "style" in attrs:
            self.inline_styles.append(tag)
        if tag in {"a", "link", "area"} and attrs.get("href"):
            self.refs.append(attrs["href"])
        if tag in {"img", "source", "script", "iframe"} and attrs.get("src"):
            self.refs.append(attrs["src"])
        if tag == "source" and attrs.get("srcset"):
            parts = [part.strip().split(" ")[0] for part in attrs["srcset"].split(",")]
            self.refs.extend(parts)
            self.images.extend(parts)
        if tag == "img" and attrs.get("src"):
            self.images.append(attrs["src"])


def load_pages():
    pages = {}
    for path in sorted(SITE.glob("*.html")):
        parser = PageParser()
        parser.feed(path.read_text(encoding="utf-8"))
        pages[path.name] = parser
    return pages


def main() -> int:
    pages = load_pages()
    errors: list[str] = []

    for page_name, parser in pages.items():
        seen = set()
        for identifier in parser.ids:
            if identifier in seen:
                errors.append(f"{page_name}: повторяющийся id «{identifier}»")
            seen.add(identifier)
        for tag in parser.inline_styles:
            errors.append(f"{page_name}: inline style у <{tag}>")

    for page_name, parser in pages.items():
        for ref in parser.refs:
            parts = urlsplit(ref)
            if parts.scheme in {"mailto", "tel", "http", "https", "data"}:
                continue
            if ref.startswith("#"):
                target_id = unquote(parts.fragment)
                if target_id and target_id not in pages[page_name].ids:
                    errors.append(f"{page_name}: якорь #{target_id} не найден")
                continue

            path_part, fragment = parts.path, parts.fragment
            target = (SITE / unquote(path_part)).resolve()
            if not target.exists():
                errors.append(f"{page_name}: не найден файл «{ref}»")
                continue
            if fragment and target.suffix == ".html":
                target_parser = pages.get(target.name)
                if target_parser is None:
                    target_parser = PageParser()
                    target_parser.feed(target.read_text(encoding="utf-8"))
                if unquote(fragment) not in target_parser.ids:
                    errors.append(f"{page_name}: якорь #{fragment} не найден в {target.name}")

    images = {Path(ref).name for parser in pages.values() for ref in parser.images if not ref.startswith("http")}
    available = {path.name for path in (SITE / "assets" / "img").glob("*")}
    unused = sorted(available - images)
    print(f"Страниц: {len(pages)}; проверено ссылок: {sum(len(p.refs) for p in pages.values())}")
    print(f"Используемых изображений: {len(images)}; неиспользуемых: {len(unused)}")
    if unused:
        print("Не используются в HTML:", ", ".join(unused))
    if errors:
        print("\nОшибки:")
        for error in errors:
            print(" -", error)
        return 1
    print("Ошибок не найдено.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
