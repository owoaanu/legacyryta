"""tests/test_phase5.py
~~~~~~~~~~~~~~~~~~~~
Test suite for Phase 5: Studio Ecosystem & Distribution:
- FEAT-012: Full Wrap-Around Cover Design Studio & Vector Barcode Engine
- FEAT-015: 1-Click POD Submission Packaging & Preflight Checklist
- FEAT-011: Collaborative Editing & Real-Time Presence Hub
"""

import os
import io
import zipfile
import asyncio
import pytest

from legacyryta.models.ast import (
    BookAST,
    Chapter,
    Paragraph,
    Metadata,
    StyleConfig,
    TOCItem,
)
from legacyryta.cover.cover_generator import (
    calculate_cover_dimensions,
    calculate_isbn13_check_digit,
    validate_isbn,
    generate_isbn13_barcode_svg,
    compile_wrap_cover_pdf,
)
from legacyryta.distribution.kdp_packager import (
    audit_submission_readiness,
    build_submission_report_html,
    build_distribution_package,
)
from legacyryta.collaboration.session_hub import SessionHub
from legacyryta.gui.server import (
    CoverDimensionRequest,
    cover_dimensions_endpoint,
    BarcodeRequest,
    generate_barcode_endpoint,
    CoverCompileRequest,
    compile_wrap_endpoint,
    DistributionAuditRequest,
    distribution_audit_endpoint,
    DistributionPackageRequest,
    distribution_package_endpoint,
)


def consume_streaming_body(res) -> bytes:
    """Helper to consume bytes from a FastAPI StreamingResponse."""
    if hasattr(res, "body") and res.body:
        return res.body
    if hasattr(res.body_iterator, "__aiter__"):
        async def _consume():
            chunks = []
            async for chunk in res.body_iterator:
                chunks.append(chunk)
            return b"".join(chunks)
        return asyncio.run(_consume())
    return b"".join(list(res.body_iterator))


@pytest.fixture
def sample_ast() -> BookAST:
    """Creates a sample book AST for testing distribution and covers."""
    chapters = []
    for i in range(1, 6):
        paragraphs = [
            Paragraph(
                id=f"p_{i}_{j}",
                text=(
                    f"This is paragraph {j} of chapter {i}. In the heart of the ancient forest, "
                    "shadows danced across the weathered stone monoliths. The whispered secrets "
                    "of the past echoed through the twilight air, stirring memories long forgotten."
                )
            )
            for j in range(1, 10)
        ]
        chapters.append(
            Chapter(
                id=f"chap_{i}",
                title=f"Chapter {i}: The Discovery",
                blocks=paragraphs
            )
        )

    return BookAST(
        metadata=Metadata(
            title="The Chronicles of Lumina",
            subtitle="The Lost Artifacts",
            author="Eleanor Vance",
            publisher="Starlight Press",
            isbn_print="9780306406157",
            language="en"
        ),
        styling=StyleConfig(preset="classic"),
        chapters=chapters,
        toc=[TOCItem(chapter_index=i, title=f"Chapter {i}: The Discovery", visible=True, level=1) for i in range(1, 6)]
    )


# =========================================================================
# 1. Cover Generation & Barcode Unit Tests
# =========================================================================

def test_cover_dimensions_paperback():
    """Verify paperback 6x9 wrap geometry and spine thickness."""
    dims = calculate_cover_dimensions(
        trim_size="6x9",
        page_count=200,
        paper_type="cream",
        binding="paperback",
        bleed=0.125
    )

    assert dims["trim_width"] == 6.0
    assert dims["trim_height"] == 9.0
    assert dims["bleed"] == 0.125
    # 200 pages * 0.0025 = 0.50 inches
    assert dims["spine_width"] == 0.5
    assert dims["spine_width_mm"] > 12.0
    # Total width = 6.0 + 6.0 + 0.5 + 2*0.125 = 12.75
    assert dims["total_width"] == 12.75
    # Total height = 9.0 + 2*0.125 = 9.25
    assert dims["total_height"] == 9.25
    assert dims["can_have_spine_text"] is True


def test_cover_dimensions_thin_spine():
    """Verify spine text threshold for manuscripts under 79 pages."""
    dims = calculate_cover_dimensions(
        trim_size="5.5x8.5",
        page_count=40,
        paper_type="white",
        binding="paperback"
    )

    assert dims["can_have_spine_text"] is False


def test_cover_dimensions_hardcover():
    """Verify hardcover case laminate wrap margins and hinge allowances."""
    dims = calculate_cover_dimensions(
        trim_size="6x9",
        page_count=300,
        paper_type="cream",
        binding="hardcover"
    )

    assert dims["wrap_margin"] == 0.625
    assert dims["hinge_margin"] == 0.375
    assert dims["total_width"] > 13.0
    assert dims["total_height"] > 10.0


def test_isbn13_check_digit_calculation():
    """Verify GS1 Modulo 10 check digit math."""
    # 978030640615 -> check digit is 7
    check = calculate_isbn13_check_digit("978030640615")
    assert check == 7

    # Validate full ISBN validator
    assert validate_isbn("978-0-306-40615-7") is True
    assert validate_isbn("9780306406157") is True
    assert validate_isbn("9780306406158") is False  # Invalid check digit


def test_vector_barcode_svg_generation():
    """Verify generation of crisp vector SVG barcode."""
    svg = generate_isbn13_barcode_svg("9780306406157", width=2.0, height=1.2)
    assert "<svg" in svg
    assert "</svg>" in svg
    assert "<rect" in svg
    assert "978" in svg
    assert "xmlns=" in svg


def test_compile_wrap_cover_pdf_typst(tmp_path):
    """Verify compiling a full wrap PDF using the Typst compiler."""
    dims = calculate_cover_dimensions("6x9", 200, "cream", "paperback")
    cover_data = {
        "title": "A Journey of Shadows",
        "subtitle": "An Epic Odyssey",
        "author": "Victoria Sterling",
        "blurb": "In a world consumed by shadow, one flame remains burning.",
        "isbn": "9780306406157",
        "publisher": "LegacyRyta Press",
        "background_color": "#1e1e2e",
        "spine_color": "#181825",
    }
    out_pdf = str(tmp_path / "test_wrap_cover.pdf")
    res = compile_wrap_cover_pdf(cover_data, dims, out_pdf, show_guides=True)

    assert os.path.exists(res)
    assert os.path.getsize(res) > 1000
    with open(res, "rb") as f:
        header = f.read(5)
        assert header == b"%PDF-"


# =========================================================================
# 2. Commercial POD Distribution Packaging Tests
# =========================================================================

def test_audit_submission_readiness(sample_ast):
    """Verify 7-point preflight audit on sample manuscript."""
    report = audit_submission_readiness(sample_ast, target_platform="kdp")

    assert "compliance_score" in report
    assert "status" in report
    assert report["compliance_score"] >= 70
    assert "estimated_pages" in report
    assert report["estimated_pages"] % 2 == 0  # Even page rule
    assert len(report["passed"]) > 0


def test_build_submission_report_html(sample_ast):
    """Verify generated HTML submission preflight report."""
    audit = audit_submission_readiness(sample_ast)
    dims = calculate_cover_dimensions("6x9", audit["estimated_pages"], "cream")
    html = build_submission_report_html(sample_ast, audit, dims)

    assert "<!DOCTYPE html>" in html
    assert "The Chronicles of Lumina" in html
    assert "Print-on-Demand Submission Preflight Report" in html


def test_build_distribution_package_zip(sample_ast):
    """Verify complete POD distribution package ZIP assembly."""
    zip_bytes = build_distribution_package(sample_ast, target_platform="kdp")

    assert isinstance(zip_bytes, bytes)
    assert len(zip_bytes) > 5000

    # Inspect ZIP buffer contents
    with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as z:
        namelist = z.namelist()
        assert "interior_print.pdf" in namelist
        assert "wrap_cover.pdf" in namelist
        assert "interior_ebook.epub" in namelist
        assert "metadata_sheet.json" in namelist
        assert "submission_report.html" in namelist

        # Validate that interior print PDF is non-empty valid PDF
        interior_data = z.read("interior_print.pdf")
        assert interior_data.startswith(b"%PDF-")

        # Validate wrap cover is non-empty valid PDF
        cover_data = z.read("wrap_cover.pdf")
        assert cover_data.startswith(b"%PDF-")

        # Validate EPUB file has content
        epub_data = z.read("interior_ebook.epub")
        assert len(epub_data) > 1000


# =========================================================================
# 3. Collaboration Session Hub Tests
# =========================================================================

def test_session_hub_lifecycle():
    """Verify SessionHub peer joining, advisory locks, chat, and disconnects."""
    async def _run():
        hub = SessionHub()

        class MockWebSocket:
            def __init__(self):
                self.client_state = 1  # CONNECTED
                self.sent_messages = []

            async def accept(self):
                pass

            async def send_json(self, data):
                self.sent_messages.append(data)

        ws1 = MockWebSocket()
        ws2 = MockWebSocket()

        # 1. Connect peer 1
        peer1 = await hub.connect(ws1, "proj_1", "p1", "Alice", "Author", "#6366f1")
        assert len(hub._sessions["proj_1"].peers) == 1
        assert ws1.sent_messages[0]["type"] == "init_session"

        # 2. Connect peer 2
        peer2 = await hub.connect(ws2, "proj_1", "p2", "Bob", "Editor", "#10b981")
        assert len(hub._sessions["proj_1"].peers) == 2

        # Verify peer 1 got "peer_joined" broadcast
        assert any(m.get("type") == "peer_joined" for m in ws1.sent_messages)

        # 3. Peer 1 acquires chapter lock
        await hub.handle_message("proj_1", "p1", {
            "type": "acquire_lock",
            "chapter_id": "chap_1",
            "chapter_title": "Chapter 1"
        })
        session = hub._sessions["proj_1"]
        assert "chap_1" in session.chapter_locks
        assert session.chapter_locks["chap_1"]["peer_id"] == "p1"

        # 4. Peer 2 attempts to acquire same lock -> should be denied
        await hub.handle_message("proj_1", "p2", {
            "type": "acquire_lock",
            "chapter_id": "chap_1"
        })
        assert any(m.get("type") == "lock_denied" for m in ws2.sent_messages)

        # 5. Peer 1 sends chat
        await hub.handle_message("proj_1", "p1", {
            "type": "chat",
            "text": "Hello Bob! I am reviewing chapter 1."
        })
        assert len(session.chat_history) == 1
        assert any(m.get("type") == "chat_message" for m in ws2.sent_messages)

        # 6. Peer 1 disconnects -> lock should be automatically released
        await hub.disconnect("proj_1", "p1")
        assert "chap_1" not in session.chapter_locks
        assert len(session.peers) == 1
        assert any(m.get("type") == "lock_released" for m in ws2.sent_messages)

    asyncio.run(_run())


# =========================================================================
# 4. FastAPI Server Endpoints Tests
# =========================================================================

def test_api_cover_dimensions_endpoint():
    """Verify /api/cover/calculate-dimensions endpoint function."""
    req = CoverDimensionRequest(
        trim_size="6x9",
        page_count=240,
        paper_type="cream",
        binding="paperback"
    )
    data = cover_dimensions_endpoint(req)
    assert data["trim_width"] == 6.0
    assert data["spine_width"] == 0.6
    assert data["can_have_spine_text"] is True


def test_api_generate_barcode_endpoint():
    """Verify /api/cover/generate-barcode endpoint function."""
    req = BarcodeRequest(isbn="9780306406157")
    data = generate_barcode_endpoint(req)
    assert "<svg" in data["svg"]
    assert data["isbn"] == "9780306406157"


def test_api_compile_wrap_endpoint():
    """Verify /api/cover/compile-wrap returns streaming PDF response."""
    req = CoverCompileRequest(
        title="The Golden Dawn",
        author="Jonathan Archer",
        trim_size="6x9",
        page_count=200,
        paper_type="cream",
        binding="paperback",
        background_color="#0f172a"
    )
    res = compile_wrap_endpoint(req)
    assert res.media_type == "application/pdf"
    pdf_bytes = consume_streaming_body(res)
    assert pdf_bytes.startswith(b"%PDF-")


def test_api_distribution_audit_endpoint(sample_ast):
    """Verify /api/distribution/audit endpoint function."""
    req = DistributionAuditRequest(ast=sample_ast, target_platform="kdp")
    data = distribution_audit_endpoint(req)
    assert data["status"] in ("READY_FOR_SUBMISSION", "WARNINGS_FOUND", "ERRORS_BLOCKING")
    assert "compliance_score" in data
    assert len(data["passed"]) > 0


def test_api_distribution_package_endpoint(sample_ast):
    """Verify /api/distribution/package returns complete zip response."""
    req = DistributionPackageRequest(ast=sample_ast, target_platform="kdp")
    res = distribution_package_endpoint(req)
    assert res.media_type == "application/zip"
    zip_bytes = consume_streaming_body(res)

    # Open zip and check contents
    with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as z:
        names = z.namelist()
        assert "interior_print.pdf" in names
        assert "wrap_cover.pdf" in names
        assert "interior_ebook.epub" in names
        assert "metadata_sheet.json" in names
        assert "submission_report.html" in names
