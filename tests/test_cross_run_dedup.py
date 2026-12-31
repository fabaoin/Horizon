from datetime import date, datetime, timezone

from src.models import ContentItem, SourceType
from src.processing.deduplication import filter_previously_published


def make_item(item_id: str, url: str) -> ContentItem:
    return ContentItem(
        id=item_id,
        source_type=SourceType.TWITTER,
        title=f"title {item_id}",
        url=url,
        published_at=datetime.now(timezone.utc),
        profile="ai-deals",
    )


def test_drops_previously_published_urls(tmp_path):
    today = date.today().isoformat()
    (tmp_path / f"{today}-1334-summary-zh.md").write_text(
        "source https://twitter.com/someone/status/tweet-1234567890 and "
        "https://example.com/deal?utm_source=x\n",
        encoding="utf-8",
    )
    items = [
        make_item("a", "https://x.com/someone/status/1234567890"),
        make_item("b", "https://example.com/deal"),
        make_item("c", "https://example.com/new-deal"),
    ]
    kept = filter_previously_published(items, tmp_path)
    assert [item.id for item in kept] == ["c"]


def test_no_posts_dir_passes_through(tmp_path):
    items = [make_item("a", "https://example.com/deal")]
    assert filter_previously_published(items, tmp_path / "missing") == items
