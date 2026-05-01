"""
EPUB Generator - VisionX BookForge AI
Converts book content into EPUB format using ebooklib.
Compatible with Amazon KDP, Google Play Books, Smashwords, Draft2Digital.
"""

import os
import json
import uuid
from datetime import datetime
from ebooklib import epub

with open("config.json") as f:
    CONFIG = json.load(f)

def parse_content_to_chapters(content_text):
    """Split content text into chapters."""
    lines = content_text.split("\n")
    chapters = []
    current_chapter = {"title": "Introduction", "content": []}

    for line in lines:
        line = line.strip()
        if not line:
            continue

        is_chapter = (
            line.startswith("CHAPTER ") or
            line.startswith("Chapter ") or
            line.startswith("UNIT ") or
            (line.isupper() and 5 < len(line) < 80 and not line.startswith("PAGE"))
        )

        if is_chapter:
            if current_chapter["content"]:
                chapters.append(current_chapter)
            current_chapter = {"title": line.title(), "content": []}
        elif line.startswith("[ILLUSTRATION:"):
            illus = line.replace("[ILLUSTRATION:", "<em>🖼 ").replace("]", "</em>")
            current_chapter["content"].append(f"<p style='color:#888;font-style:italic'>{illus}</p>")
        elif line.startswith("PAGE "):
            current_chapter["content"].append(f"<p><strong>{line}</strong></p>")
        else:
            current_chapter["content"].append(f"<p>{line}</p>")

    if current_chapter["content"]:
        chapters.append(current_chapter)

    return chapters if chapters else [{"title": "Content", "content": [f"<p>{content_text[:5000]}</p>"]}]

def create_epub(book_id, book_type, brand, title, author, subtitle, content_text, cover_path=None):
    """Generate a complete EPUB file."""
    os.makedirs("books/final_epub", exist_ok=True)
    epub_path = f"books/final_epub/{book_id}.epub"

    brand_config = CONFIG["brands"].get(brand, list(CONFIG["brands"].values())[0])
    primary = brand_config["cover_colors"]["primary"]
    accent = brand_config["cover_colors"]["accent"]

    book = epub.EpubBook()
    book.set_identifier(str(uuid.uuid4()))
    book.set_title(title)
    book.set_language("en")
    book.add_author(author)

    if subtitle:
        book.add_metadata("DC", "description", subtitle)

    book.add_metadata("DC", "publisher", brand)
    book.add_metadata("DC", "rights", f"Copyright © {datetime.now().year} {author}. All rights reserved.")
    book.add_metadata("DC", "date", datetime.now().strftime("%Y-%m-%d"))

    # Cover image
    if cover_path and os.path.exists(cover_path):
        with open(cover_path, "rb") as cf:
            cover_content = cf.read()
        book.set_cover("cover.png", cover_content)

    # CSS style
    css_content = f"""
body {{
    font-family: Georgia, 'Times New Roman', serif;
    font-size: 1em;
    line-height: 1.7;
    color: #1a1a1a;
    margin: 0;
    padding: 0;
}}
h1 {{
    font-size: 2em;
    color: {primary};
    text-align: center;
    margin-top: 2em;
    margin-bottom: 0.5em;
    font-family: 'Helvetica Neue', Arial, sans-serif;
}}
h2 {{
    font-size: 1.4em;
    color: {primary};
    margin-top: 2em;
    margin-bottom: 0.5em;
    font-family: 'Helvetica Neue', Arial, sans-serif;
    border-bottom: 2px solid {accent};
    padding-bottom: 0.3em;
}}
p {{
    text-align: justify;
    margin: 0.5em 0;
    hyphens: auto;
}}
.title-page {{
    text-align: center;
    padding: 3em 2em;
}}
.title-page h1 {{
    font-size: 2.5em;
    margin-bottom: 0.5em;
}}
.subtitle {{
    font-size: 1.2em;
    color: {accent};
    margin-bottom: 1em;
    font-style: italic;
}}
.author {{
    font-size: 1.1em;
    margin-top: 2em;
}}
.publisher {{
    font-size: 0.9em;
    color: #666;
    margin-top: 0.5em;
}}
.copyright {{
    padding: 2em;
    font-size: 0.85em;
    color: #444;
}}
.illustration {{
    color: #888;
    font-style: italic;
    border-left: 3px solid {accent};
    padding-left: 1em;
    margin: 1em 0;
}}
"""
    style = epub.EpubItem(uid="style", file_name="style.css", media_type="text/css", content=css_content)
    book.add_item(style)

    chapters_data = parse_content_to_chapters(content_text)
    epub_chapters = []
    spine = ["nav"]

    # Title page
    year = datetime.now().year
    title_html = f"""
<html><head><link rel='stylesheet' href='style.css'/></head>
<body>
<div class='title-page'>
<h1>{title}</h1>
{'<p class="subtitle">' + subtitle + '</p>' if subtitle else ''}
<p class='author'>by {author}</p>
<p class='publisher'>{brand} — VisionX Books</p>
</div>
</body></html>"""
    title_chapter = epub.EpubHtml(title="Title Page", file_name="title.xhtml", lang="en")
    title_chapter.content = title_html
    title_chapter.add_link(href="style.css", rel="stylesheet", type="text/css")
    book.add_item(title_chapter)
    epub_chapters.append(title_chapter)
    spine.append(title_chapter)

    # Copyright page
    copyright_html = f"""
<html><head><link rel='stylesheet' href='style.css'/></head>
<body>
<div class='copyright'>
<p>Copyright © {year} {author}</p>
<p>All rights reserved. No part of this publication may be reproduced or transmitted without prior written permission.</p>
<p>Published by {brand} — VisionX Books</p>
<p>Distributed via Amazon KDP, Google Play Books, Smashwords, and Draft2Digital.</p>
<p><strong>No refund policy applies to digital products. All sales are final.</strong></p>
</div>
</body></html>"""
    copyright_chapter = epub.EpubHtml(title="Copyright", file_name="copyright.xhtml", lang="en")
    copyright_chapter.content = copyright_html
    copyright_chapter.add_link(href="style.css", rel="stylesheet", type="text/css")
    book.add_item(copyright_chapter)
    epub_chapters.append(copyright_chapter)
    spine.append(copyright_chapter)

    # Content chapters
    for i, ch_data in enumerate(chapters_data):
        ch_title = ch_data["title"]
        ch_content = "\n".join(ch_data["content"])
        ch_html = f"""
<html><head><link rel='stylesheet' href='style.css'/></head>
<body>
<h2>{ch_title}</h2>
{ch_content}
</body></html>"""
        ch = epub.EpubHtml(title=ch_title, file_name=f"chapter_{i+1}.xhtml", lang="en")
        ch.content = ch_html
        ch.add_link(href="style.css", rel="stylesheet", type="text/css")
        book.add_item(ch)
        epub_chapters.append(ch)
        spine.append(ch)

    book.toc = [(epub.Section(c.title), [c]) for c in epub_chapters]
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = spine

    epub.write_epub(epub_path, book)
    print(f"[EPUB] ✅ EPUB created: {epub_path}")
    return epub_path
