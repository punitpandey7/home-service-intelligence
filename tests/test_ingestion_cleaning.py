import json

from src.ingestion import ingest_uploaded_file
from src.cleaning import clean_records
from src.storage import init_db, upsert_records, load_records, clear_records


def test_ingest_csv_and_clean(tmp_path):
    sample = b"""source_platform,original_url,publication_date,original_text,service_category,city,language,source_type
Google Play,https://example.com/review/1,2025-01-10,"Technician arrived late but fixed the issue.",AC Repair,Mumbai,en,app_review
Reddit,https://example.com/post/2,2025-02-01,"Used a local plumber instead because booking felt confusing.",Plumbing,Delhi,en,forum_post
Reddit,https://example.com/post/2,2025-02-01,"Used a local plumber instead because booking felt confusing.",Plumbing,Delhi,en,forum_post
YouTube,not-a-url,2025-03-05,"ok",,,en,comment
"""
    res = ingest_uploaded_file("sample.csv", sample)
    assert len(res.records) == 4
    assert any(i.level == "warning" for i in res.issues)  # missing record_id/collection_date + bad url

    cleaned, report = clean_records(res.records)
    assert report["input_count"] == 4
    assert report["duplicates_removed"] == 1
    assert report["output_count"] == 3
    # original text preserved
    assert all("original_text" in r for r in cleaned)
    assert all(r["original_text"] for r in cleaned)

    db = tmp_path / "test.db"
    init_db(db)
    clear_records(db)
    n = upsert_records(cleaned, db)
    assert n == 3
    loaded = load_records(db)
    assert len(loaded) == 3


def test_ingest_json_list():
    payload = [
        {
            "source_platform": "Google Play",
            "original_url": "https://example.com/r/10",
            "original_text": "The cleaning service was good and easy to book.",
            "service_category": "Cleaning",
            "city": "Pune",
        }
    ]
    res = ingest_uploaded_file("sample.json", json.dumps(payload).encode("utf-8"))
    assert len(res.records) == 1
    cleaned, report = clean_records(res.records)
    assert report["output_count"] == 1
    assert cleaned[0]["mentions_home_service_generic"] is True
