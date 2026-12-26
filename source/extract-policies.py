"""Rebuild policies.json from the published pre-redesign revision. Python 3.10+, curl.

Run with --check-live to compare the archived pages with GitHub Pages before
extraction. After a redesign the live HTML is expected to differ.
"""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET


REV = "8a0eb4f86aed4008ea1b4d2baed61aca117847ba"
ARCHIVE = f"https://raw.githubusercontent.com/gigglegrig/fishdeck/{REV}/docs/"
LIVE = "https://gigglegrig.github.io/fishdeck/"
HASHES = {
    "terms.html": "db405ed19102fd20d5c6c94cf97dd9f9e2632b2baef2d93f68f9f2dbb5590e8d",
    "privacy.html": "3b12675f08c82732fb4638eb5241eac5addeb2f7da9a661e9939d4af6d65562d",
    "i18n.js": "ab9d85e0e9928c14bec4c21b6a1461c1649df924e31b66b17da89e8484869f4e",
}


def fetch(url):
    return subprocess.check_output(["curl", "-fsS", "--max-time", "30", url])


def extract(section, name):
    # The old privacy h1 is a tagline. The document name is its eyebrow.
    title = section.findtext("h1" if name == "terms" else "p[@class='eyebrow']")
    intro = section.find("p[@class='intro']")
    intro.attrib.clear()
    scope, date = section.findtext("p[@class='meta']").split("·")
    applicability = ET.Element("p")
    applicability.text = scope.strip()
    card = section.find("div[@class='card']")
    for link in card.iter("a"):
        href = link.attrib["href"].removeprefix("./")
        link.attrib = {"href": href}
    blocks = [intro, applicability, *card]
    html = "\n".join(ET.tostring(b, encoding="unicode", method="html").strip() for b in blocks)
    rendered = ET.fromstring(f"<article>{html}</article>")
    for original, restored in zip(blocks, rendered, strict=True):
        if list(original.itertext()) != list(restored.itertext()):
            raise ValueError(f"Text mismatch in {name}: {original.tag}")
    return {"title": title, "date": date.strip(), "html": html}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-live", action="store_true")
    args = parser.parse_args()
    policies = {}
    for file, sha in HASHES.items():
        raw = fetch(ARCHIVE + file)
        if hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError(f"Unexpected archive hash for {file}")
        if args.check_live and fetch(LIVE + file) != raw:
            raise ValueError(f"Published version differs for {file}")
        print(file, sha)
        if file == "i18n.js":  # Only toggled existing data-lang sections.
            continue
        # Normalise the boolean hidden attribute and literal ampersands for XML.
        body = raw.decode("utf-8").split("<main>")[1].split("</main>")[0]
        body = body.replace(" hidden>", ">").replace(" & ", " &amp; ")
        sections = ET.fromstring("<main>" + body + "</main>")
        name = Path(file).stem
        policies[name] = {s.attrib["data-lang"]: extract(s, name) for s in sections}
    output = json.dumps(policies, ensure_ascii=False, indent=2) + "\n"
    Path(__file__).with_name("policies.json").write_text(output, encoding="utf-8")


if __name__ == "__main__":
    main()
