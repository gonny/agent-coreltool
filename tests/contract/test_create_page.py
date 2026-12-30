from decimal import Decimal

from agent_coreltool.application.create_page import (
    CreatePageCommand,
    CreatePageUseCase,
    CreationState,
)
from agent_coreltool.adapters.fake_document_creation import FakeDocumentCreation
from agent_coreltool.domain.page import LineStyle


def test_success_passes_valid_request_and_identifies_document():
    fake = FakeDocumentCreation()
    outcome = CreatePageUseCase(fake).execute(
        CreatePageCommand("30", "40")
    )
    assert outcome.state is CreationState.SUCCESS
    assert outcome.document_id == "fake-document-1"
    assert len(fake.calls) == 1
    request = fake.calls[0]
    assert request.page.width_mm == Decimal("30")
    assert request.page.height_mm == Decimal("40")
    assert request.stitch_line.offset_mm == Decimal("1.5")


def test_invalid_request_never_calls_port():
    fake = FakeDocumentCreation()
    outcome = CreatePageUseCase(fake).execute(
        CreatePageCommand("30", None)
    )
    assert outcome.state is CreationState.NOT_CREATED
    assert fake.calls == []


def test_missing_or_unrecognized_unit_never_calls_port():
    for width_unit in (None, "in", ""):
        fake = FakeDocumentCreation()
        outcome = CreatePageUseCase(fake).execute(
            CreatePageCommand("30", "40", width_unit=width_unit)
        )
        assert outcome.state is CreationState.NOT_CREATED
        assert fake.calls == []


def test_explicit_override_reaches_port_without_replacing_defaults():
    fake = FakeDocumentCreation()
    CreatePageUseCase(fake).execute(
        CreatePageCommand(
            "40", "30",
            line_offset=Decimal("2"),
            line_style=LineStyle.SOLID,
        )
    )
    line = fake.calls[0].stitch_line
    assert line.offset_mm == Decimal("2")
    assert line.style is LineStyle.SOLID
    assert line.thickness.is_hairline
    assert line.radius_mm == Decimal("0")


def test_cut_line_enabled_and_disabled_reach_request_only_when_valid():
    fake = FakeDocumentCreation()
    CreatePageUseCase(fake).execute(
        CreatePageCommand(
            "30", "40", cut_line=True, cut_line_radius=Decimal("2")
        )
    )
    assert fake.calls[0].cut_line is not None
    assert fake.calls[0].cut_line.radius_mm == Decimal("2")

    fake = FakeDocumentCreation()
    CreatePageUseCase(fake).execute(CreatePageCommand("30", "40"))
    assert fake.calls[0].cut_line is None

    fake = FakeDocumentCreation()
    outcome = CreatePageUseCase(fake).execute(
        CreatePageCommand(
            "30", "40", cut_line=True, cut_line_radius=Decimal("-1")
        )
    )
    assert outcome.state is CreationState.NOT_CREATED
    assert fake.calls == []


def test_fake_reports_not_created_partial_unknown_without_retry():
    for mode, expected in (
        ("not_created", CreationState.NOT_CREATED),
        ("partial", CreationState.PARTIAL),
        ("unknown", CreationState.UNKNOWN),
    ):
        fake = FakeDocumentCreation(mode=mode)
        outcome = CreatePageUseCase(fake).execute(CreatePageCommand("30", "40"))
        assert outcome.state is expected
        assert len(fake.calls) == 1


def test_side_line_uses_same_default_as_rectangle():
    fake = FakeDocumentCreation()
    CreatePageUseCase(fake).execute(CreatePageCommand("30", "40", sewing_shape="sides"))
    assert fake.calls[0].stitch_line.offset_mm == Decimal("1.5")
