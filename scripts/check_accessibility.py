#!/usr/bin/env python3
"""Dependency-free accessibility and mobile-readiness smoke tests for public HTML."""
from html.parser import HTMLParser
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "index.html",
    "source/index.html",
    "compare/index.html",
    "research/index.html",
    "methodology/index.html",
]
ERRORS = []

class AuditParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.ids = set()
        self.labels = set()
        self.controls = []
        self.links = []
        self.images = []
        self.canvases = []
        self.headings = []
        self.main_count = 0
        self.html_lang = None
        self.viewport = False
        self.skip_target = False
        self._label_for = None
        self._label_depth = 0
        self._text_stack = []
        self._active_anchor = None
        self._active_button = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if tag == "html":
            self.html_lang = a.get("lang")
        if tag == "meta" and a.get("name", "").lower() == "viewport":
            self.viewport = True
        if tag == "main":
            self.main_count += 1
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "label" and a.get("for"):
            self.labels.add(a["for"])
        if tag in {"input", "select", "textarea"}:
            self.controls.append((tag, a))
        if tag == "a":
            self.links.append(a)
            if a.get("href") == "#main-content":
                self.skip_target = True
            self._active_anchor = [a, ""]
        if tag == "button":
            self._active_button = [a, ""]
        if tag == "img":
            self.images.append(a)
        if tag == "canvas":
            self.canvases.append(a)
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.headings.append(tag)
        if tag not in {"input", "meta", "link", "img", "br", "hr", "source", "area", "base", "embed", "param", "track", "wbr"}:
            self._text_stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "a" and self._active_anchor:
            self._active_anchor = None
        if tag == "button" and self._active_button:
            self._active_button = None
        if tag in self._text_stack:
            self._text_stack = self._text_stack[:len(self._text_stack)-1-self._text_stack[::-1].index(tag)]

    def handle_data(self, data):
        if self._active_anchor:
            self._active_anchor[1] += data.strip()
        if self._active_button:
            self._active_button[1] += data.strip()

for rel in PAGES:
    path = ROOT / rel
    if not path.exists():
        ERRORS.append(f"{rel}: page missing")
        continue
    html = path.read_text(encoding="utf-8")
    parser = AuditParser()
    parser.feed(html)
    if parser.html_lang != "en":
        ERRORS.append(f"{rel}: html element must declare lang='en'")
    if not parser.viewport:
        ERRORS.append(f"{rel}: responsive viewport meta tag missing")
    if parser.main_count != 1:
        ERRORS.append(f"{rel}: expected exactly one main landmark, found {parser.main_count}")
    if not parser.skip_target or "main-content" not in parser.ids:
        ERRORS.append(f"{rel}: skip link to #main-content is required")
    if parser.headings.count("h1") != 1:
        ERRORS.append(f"{rel}: expected exactly one h1 heading")
    for tag, attrs in parser.controls:
        control_id = attrs.get("id")
        if not (attrs.get("aria-label") or attrs.get("aria-labelledby") or attrs.get("title") or (control_id and control_id in parser.labels)):
            ERRORS.append(f"{rel}: {tag} control lacks an accessible name (id={control_id})")
    for attrs in parser.images:
        if "alt" not in attrs:
            ERRORS.append(f"{rel}: image missing alt attribute")
    for attrs in parser.canvases:
        if not (attrs.get("aria-label") or attrs.get("aria-labelledby")):
            ERRORS.append(f"{rel}: canvas missing accessible name")
    for attrs in parser.links:
        if attrs.get("target") == "_blank" and "noopener" not in attrs.get("rel", "").split():
            ERRORS.append(f"{rel}: target=_blank link must include rel=noopener")
    if "focus-visible" not in html:
        ERRORS.append(f"{rel}: visible keyboard focus styles missing")
    if "prefers-reduced-motion" not in html:
        ERRORS.append(f"{rel}: reduced-motion preference not respected")
    if "@media" not in html or "max-width" not in html:
        ERRORS.append(f"{rel}: responsive breakpoint missing")

if ERRORS:
    print("ACCESSIBILITY / MOBILE SMOKE TEST FAILED")
    for error in ERRORS:
        print(f"- {error}")
    sys.exit(1)
print(f"ACCESSIBILITY / MOBILE SMOKE TEST PASSED: {len(PAGES)} pages checked for landmarks, names, keyboard focus, reduced motion, and responsive viewport.")
