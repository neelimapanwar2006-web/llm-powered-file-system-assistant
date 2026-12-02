from pathlib import Path
import pytest
from docx import Document
from reportlab.pdfgen import canvas
import fs_tools

@pytest.fixture
def def_workspace(tmp_path, monkeypatch):
    monkeypatch.setattr(fs_tools, "BASE_DIR", tmp_path)
    (tmp_path / "resumes").mkdir()
    return tmp_path

def test_read_txt_and_metadata(def_workspace):
    path = def_workspace / "resumes" / "person.txt"
    path.write_text("Python and SQL experience", encoding="utf-8")
    result = fs_tools.read_file("resumes/person.txt")
    assert result["success"] is True
    assert "Python" in result["content"]
    assert result["metadata"]["extension"] == ".txt"

def test_read_docx(def_workspace):
    path = def_workspace / "resumes" / "person.docx"
    doc = Document(); doc.add_paragraph("LangChain and RAG experience"); doc.save(path)
    assert "LangChain" in fs_tools.read_file("resumes/person.docx")["content"]

def test_read_pdf(def_workspace):
    path = def_workspace / "resumes" / "person.pdf"
    pdf = canvas.Canvas(str(path)); pdf.drawString(72, 750, "Python developer experience"); pdf.save()
    assert "Python" in fs_tools.read_file("resumes/person.pdf")["content"]

def test_list_and_extension_filter(def_workspace):
    (def_workspace / "resumes" / "a.txt").write_text("A")
    (def_workspace / "resumes" / "b.txt").write_text("B")
    (def_workspace / "resumes" / "c.pdf").write_bytes(b"not parsed for listing")
    assert len(fs_tools.list_files("resumes")) == 3
    assert len(fs_tools.list_files("resumes", ".pdf")) == 1

def test_write_creates_parent_directories(def_workspace):
    result = fs_tools.write_file("output/nested/summary.md", "Candidate summary")
    assert result["success"] is True
    assert (def_workspace / "output/nested/summary.md").read_text() == "Candidate summary"

def test_search_is_case_insensitive_and_returns_context(def_workspace):
    (def_workspace / "resumes" / "a.txt").write_text("Built systems with PYTHON and SQL.")
    result = fs_tools.search_in_file("resumes/a.txt", "python")
    assert result["success"] is True
    assert result["total_matches"] == 1
    assert "PYTHON" in result["matches"][0]["context"]

def test_missing_file_and_empty_keyword(def_workspace):
    assert fs_tools.read_file("resumes/missing.txt")["success"] is False
    assert fs_tools.search_in_file("resumes/missing.txt", "x")["success"] is False
    assert fs_tools.search_in_file("resumes/missing.txt", " ")["success"] is False

def test_rejects_path_outside_workspace(def_workspace, tmp_path):
    outside = tmp_path.parent / "outside.txt"
    outside.write_text("secret")
    result = fs_tools.read_file(str(outside))
    assert result["success"] is False
