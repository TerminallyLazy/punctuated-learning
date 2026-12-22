"""Check the offline field note's structure, output links and plotted figures."""

from pathlib import Path
from urllib.parse import urlsplit

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]


def check():
    needles = [
        ["A memory can", "outlive permission.", "An old chat kept a copy."],
        ["Tuesday.", "March 15", "Conflict."],
        ["Personal preference", "Working notes"],
        ["219 / 470", "0 / 72", "32,768"],
        ["358", "337", "445", "206"],
        ["14 / 16", "10 / 16", "36%"],
        ["Absent", "Present", "Retire the summary"],
        ["Peer examples", "8,580", "pink", "foam"],
        ["627", "2,352", "0.19"],
    ]
    reference = (ROOT / "evidence.md").read_text()
    with pdf.open(ROOT / "field_note.pdf") as doc:
        assert len(doc) == len(needles)
        assert doc.metadata["title"] == "Tree Ring Memory | A memory can outlive permission"
        assert [v[2] for v in doc.get_toc()] == list(range(1, len(doc) + 1))
        citations = set()
        for i, page in enumerate(doc):
            assert page.rect == pdf.Rect(0, 0, 612, 792)
            content = " ".join(page.get_text().split())
            assert all(s in content for s in needles[i]), (i + 1, content)
            assert not any(
                s in content for s in ("\ufffd", "@@", "{{", "\u200b", "\u2011", "\u2013", "\u2014")
            )
            assert f"{i + 1:02} / 09" in content
            for block in page.get_text("blocks"):
                assert pdf.Rect(15, 15, 597, 777).contains(pdf.Rect(block[:4])), (i + 1, block)
            targets = []
            for link in page.get_links():
                assert page.rect.contains(link["from"])
                if link["kind"] == pdf.LINK_URI:
                    uri = link["uri"]
                    parts = urlsplit(uri)
                    assert parts.scheme == "https" and parts.netloc and uri in reference, uri
                    citations.add(uri)
                elif link["kind"] == pdf.LINK_NAMED:
                    targets.append(int(link["page"]))
                elif link["kind"] == pdf.LINK_GOTO:
                    targets.append(link["page"] + 1)
                else:
                    raise ValueError(link)
            if not i:
                assert targets == list(range(2, len(doc) + 1))
            else:
                assert 1 in targets and set(targets).issubset({1, 9})
        print(
            f"PASS {len(doc)} pages and bookmarks, {len(citations)} distinct linked sources, internal links, bounds and key figures."
        )


if __name__ == "__main__":
    check()
