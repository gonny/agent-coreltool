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
    page = document.ActivePage
    assert abs(page.SizeWidth - 30.0) <= 0.01
    assert abs(page.SizeHeight - 40.0) <= 0.01
    assert page.Shapes.Count == 1
    shape = page.Shapes.Item(1)
    assert abs(shape.SizeWidth - 27.0) <= 0.01
    assert abs(shape.SizeHeight - 37.0) <= 0.01
    assert abs(shape.Outline.Width) <= 0.01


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
