import struct
import sys

import pytest

pytestmark = [
    pytest.mark.corel_integration,
    pytest.mark.skipif(
        sys.platform != "win32",
        reason="requires Windows with licensed CorelDRAW 2024",
    ),
]


@pytest.fixture
def corel_client():
    if struct.calcsize("P") != 8:
        pytest.skip("requires 64-bit CPython")
    try:
        import win32com.client
    except ImportError:
        pytest.skip("requires optional pywin32 Windows dependency")

    application = win32com.client.Dispatch("CorelDRAW.Application")
    if getattr(application, "VersionMajor", None) != 25:
        pytest.skip("requires CorelDRAW 2024/API version 25")
    application.Visible = True
    yield win32com.client


def test_real_30_by_40_document_and_no_save(corel_client):
    from agent_coreltool.adapters.coreldraw_document_creation import (
        CorelDrawDocumentCreation,
    )
    from agent_coreltool.application.create_page import (
        CreatePageCommand,
        CreatePageUseCase,
    )
    from agent_coreltool.ports.document_creation import CreationState

    adapter = CorelDrawDocumentCreation(com_client=corel_client)
    outcome = CreatePageUseCase(adapter).execute(CreatePageCommand("30", "40"))

    assert outcome.state is CreationState.SUCCESS
    assert outcome.document_id

    application = corel_client.Dispatch("CorelDRAW.Application")
    document = application.ActiveDocument
    assert document.Unit == 3
    assert document.Pages.Count == 1
    page = document.ActivePage
    assert abs(page.SizeWidth - 30.0) <= 0.01
    assert abs(page.SizeHeight - 40.0) <= 0.01
    assert page.Shapes.Count == 1
    shape = page.Shapes.Item(1)
    assert abs(shape.SizeWidth - 27.0) <= 0.01
    assert abs(shape.SizeHeight - 37.0) <= 0.01
    assert abs(shape.Outline.Width) <= 0.01
    assert_stitch_line_offset(shape, page, 1.5)


@pytest.mark.parametrize(
    "offset,style,thickness,radius",
    [
        (2.0, "dashed", None, 0.0),
        (1.5, "solid", None, 0.0),
        (1.5, "dashed", 0.25, 0.0),
        (1.5, "dashed", None, 1.0),
    ],
)
def test_real_individual_line_override(
    corel_client, offset, style, thickness, radius
):
    from agent_coreltool.adapters.coreldraw_document_creation import (
        CorelDrawDocumentCreation,
    )
    from agent_coreltool.application.create_page import (
        CreatePageCommand,
        CreatePageUseCase,
    )
    from agent_coreltool.domain.page import LineStyle
    from agent_coreltool.ports.document_creation import CreationState

    command = CreatePageCommand(
        "30",
        "40",
        line_offset=offset,
        line_style=LineStyle.SOLID if style == "solid" else LineStyle.DASHED,
        line_thickness=thickness,
        line_radius=radius,
    )
    outcome = CreatePageUseCase(
        CorelDrawDocumentCreation(com_client=corel_client)
    ).execute(command)

    assert outcome.state is CreationState.SUCCESS
    document = corel_client.Dispatch("CorelDRAW.Application").ActiveDocument
    assert document.Pages.Count == 1
    shape = document.ActivePage.Shapes.Item(1)
    assert abs(shape.SizeWidth - (30.0 - 2.0 * offset)) <= 0.01
    assert abs(shape.SizeHeight - (40.0 - 2.0 * offset)) <= 0.01


def test_real_wider_than_tall_document_without_save(corel_client):
    from agent_coreltool.adapters.coreldraw_document_creation import (
        CorelDrawDocumentCreation,
    )
    from agent_coreltool.application.create_page import (
        CreatePageCommand,
        CreatePageUseCase,
    )
    from agent_coreltool.ports.document_creation import CreationState

    adapter = CorelDrawDocumentCreation(com_client=corel_client)
    outcome = CreatePageUseCase(adapter).execute(CreatePageCommand("50", "20"))

    assert outcome.state is CreationState.SUCCESS
    application = corel_client.Dispatch("CorelDRAW.Application")
    document = application.ActiveDocument
    page = document.ActivePage
    assert abs(page.SizeWidth - 50.0) <= 0.01
    assert abs(page.SizeHeight - 20.0) <= 0.01
    assert page.Shapes.Count == 1
    shape = page.Shapes.Item(1)
    assert_stitch_line_offset(shape, page, 1.5)


def assert_stitch_line_offset(shape, page, offset):
    page_x, page_y, page_width, page_height = page.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    x, y, width, height = shape.GetBoundingBox(0.0, 0.0, 0.0, 0.0)
    assert abs(x - (page_x + offset)) <= 0.01
    assert abs(y - (page_y + offset)) <= 0.01
    assert abs((x + width) - (page_x + page_width - offset)) <= 0.01
    assert abs((y + height) - (page_y + page_height - offset)) <= 0.01
