from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
HTML_FILE = ROOT / "index.html"


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.references = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        element_id = attributes.get("id")
        if element_id:
            self.ids.add(element_id)

        for attribute in ("href", "src"):
            value = attributes.get(attribute)
            if value:
                self.references.append((tag, attribute, value))


def validate_site():
    parser = SiteParser()
    parser.feed(HTML_FILE.read_text(encoding="utf-8"))
    parser.close()

    errors = []
    for tag, attribute, value in parser.references:
        url = urlsplit(value)
        if url.scheme or url.netloc:
            continue

        target_path = unquote(url.path)
        target_file = (HTML_FILE.parent / target_path).resolve() if target_path else HTML_FILE
        if not target_file.is_file():
            errors.append(f"{tag} {attribute} points to missing file: {value}")
        elif url.fragment and target_file == HTML_FILE.resolve():
            if unquote(url.fragment) not in parser.ids:
                errors.append(f"{tag} {attribute} points to missing section: {value}")

    if errors:
        raise SystemExit("\n".join(errors))

    print("Site checks passed: local files and section links exist.")


if __name__ == "__main__":
    validate_site()
