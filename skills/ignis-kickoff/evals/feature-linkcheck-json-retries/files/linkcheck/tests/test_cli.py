from linkcheck.cli import read_urls


def test_read_urls_skips_blank_and_comments(tmp_path):
    f = tmp_path / "urls.txt"
    f.write_text("https://a.example\n\n# note\nhttps://b.example\n")
    assert read_urls(str(f)) == ["https://a.example", "https://b.example"]
