from backend.app.main import safe_download_filename


def test_download_filename_keeps_readable_unicode_title():
    assert safe_download_filename("Отчёт за декабрь") == "Отчёт за декабрь.docx"


def test_download_filename_removes_path_and_header_control_characters():
    filename = safe_download_filename('../../report\\r\\nContent-Disposition: bad')
    assert "/" not in filename
    assert "\\" not in filename
    assert "\\r" not in filename
    assert "\\n" not in filename
    assert ":" not in filename
    assert filename.endswith(".docx")


def test_download_filename_falls_back_when_title_has_no_safe_characters():
    assert safe_download_filename("...") == "document.docx"
