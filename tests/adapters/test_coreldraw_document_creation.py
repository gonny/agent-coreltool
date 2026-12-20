from decimal import Decimal

import pytest

from agent_coreltool.adapters.coreldraw_document_creation import (
    CDR_MILLIMETER,
    CDR_HAIRLINE,
    CorelDrawDocumentCreation,
)
from agent_coreltool.application.create_page import CreatePageCommand
from agent_coreltool.domain.page import LineStyle
from agent_coreltool.ports.document_creation import CreationState


class Outline:
    def __init__(self, calls):
        self.calls = calls
        self.Width = None
        self.Style = None
        self.Color = Color(calls)

    def __setattr__(self, name, value):
        if name in ("Width", "Style"):
            calls = getattr(self, "calls", None)
            if calls is not None and value is not None:
                calls.append((name, value))
        super().__setattr__(name, value)


class Shape:
    def __init__(self, calls):
        self.calls = calls
        self.Outline = Outline(calls)
        self.Fill = Fill(calls)
        self.Name = None

    def __setattr__(self, name, value):
        if name == "Name":
            calls = getattr(self, "calls", None)
            if calls is not None and value is not None:
                calls.append(("Name", value))
        super().__setattr__(name, value)


class Color:
    def __init__(self, calls):
        self.calls = calls

    def RGBAssign(self, red, green, blue):
        self.calls.append(("RGBAssign", (red, green, blue), {}))


class Fill:
    def __init__(self, calls):
        self.calls = calls

    def ApplyNoFill(self):
        self.calls.append(("ApplyNoFill", (), {}))


class Layer:
    def __init__(self, calls):
        self.calls = calls

    def CreateRectangle2(self, x, y, width, height,
                         radius_ul, radius_ur, radius_lr, radius_ll):
        self.calls.append((
            "CreateRectangle2",
            (x, y, width, height,
             radius_ul, radius_ur, radius_lr, radius_ll),
            {},
        ))
        return Shape(self.calls)


class Page:
    def __init__(self, calls, setsize_error=None):
        self.calls = calls
        self.ActiveLayer = Layer(calls)
        self.setsize_error = setsize_error
        self.SizeWidth = None
        self.SizeHeight = None

    def SetSize(self, width, height):
        self.calls.append(("SetSize", (width, height), {}))
        if self.setsize_error is not None:
            raise self.setsize_error

    def GetBoundingBox(self, x, y, width, height):
        self.calls.append(
            ("GetBoundingBox", (x, y, width, height), {})
        )
        return 10.0, 20.0, 30.0, 40.0


class Document:
    def __init__(self, calls, name="Graphic1", page_error=None):
        self.calls = calls
        self.Name = name
        self.Unit = None
        self.ActivePage = Page(calls, page_error)

    def __setattr__(self, name, value):
        if name == "Unit":
            calls = getattr(self, "calls", None)
            if calls is not None and value is not None:
                calls.append(("Unit", (value,), {}))
        super().__setattr__(name, value)


class Documents:
    def __init__(self, document):
        self.document = document
        self.Count = 0

    def Item(self, index):
        if index == 1 and self.document is not None:
            return self.document
        raise IndexError("document not found")


class Application:
    def __init__(self, calls, document=None, create_error=None):
        self.calls = calls
        self.document = document
        self.create_error = create_error
        self.Visible = None
        self.Documents = Documents(document)

    def CreateDocument(self):
        self.calls.append(("CreateDocument", (), {}))
        if self.create_error is not None:
            raise self.create_error
        self.Documents.Count = 1
        return self.document

    def CreateOutlineStyle(self, dash_dot_count, *lengths):
        self.calls.append(("CreateOutlineStyle",
                           (dash_dot_count, *lengths), {}))
        return ("outline-style", dash_dot_count, lengths)


class ComClient:
    def __init__(self, application=None, dispatch_error=None):
        self.application = application
        self.dispatch_error = dispatch_error
        self.calls = []

    def Dispatch(self, progid):
        self.calls.append(("Dispatch", (progid,), {}))
        if self.dispatch_error is not None:
            raise self.dispatch_error
        return self.application


def request_for(width="30", height="40", **overrides):
    from agent_coreltool.application.create_page import CreatePageUseCase

    use_case = CreatePageUseCase
    command = CreatePageCommand(width, height, **overrides)
    from agent_coreltool.domain.page import PageDimensions, StitchLine, LineThickness

    thickness = (
        LineThickness.hairline()
        if command.line_thickness is None
        else LineThickness.of(command.line_thickness)
    )
    page = PageDimensions(
        command.width,
        command.height,
        command.width_unit,
        command.height_unit,
    )
    line = StitchLine(
        page,
        offset_mm=command.line_offset,
        style=command.line_style,
        thickness=thickness,
        radius_mm=command.line_radius,
    )
    from agent_coreltool.domain.page import CreatePageRequest, CutLine
    cut_line = (
        CutLine(page, radius_mm=overrides.pop("cut_line_radius", Decimal("0")))
        if overrides.pop("cut_line", False)
        else None
    )
    return CreatePageRequest(page, line, cut_line)


def test_default_30_by_40_mapping_and_call_order():
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for()
    )

    assert outcome.state is CreationState.SUCCESS
    assert outcome.document_id == "Graphic1"
    assert calls == [
        ("CreateDocument", (), {}),
        ("Unit", (CDR_MILLIMETER,), {}),
        ("SetSize", (30.0, 40.0), {}),
        ("GetBoundingBox", (0.0, 0.0, 0.0, 0.0), {}),
        ("CreateRectangle2",
         (11.5, 21.5, 27.0, 37.0, 0.0, 0.0, 0.0, 0.0), {}),
        ("CreateOutlineStyle", (2, 1.0, 1.0), {}),
        ("Style", ("outline-style", 2, (1.0, 1.0))),
        ("Width", CDR_HAIRLINE),
        ("ApplyNoFill", (), {}),
        ("Name", "SEWING_LINE"),
    ]


def test_wider_than_tall_mapping():
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for("50", "20")
    )

    assert outcome.state is CreationState.SUCCESS
    assert ("SetSize", (50.0, 20.0), {}) in calls
    assert ("CreateRectangle2",
            (11.5, 21.5, 47.0, 17.0, 0.0, 0.0, 0.0, 0.0), {}) in calls


@pytest.mark.parametrize(
    "overrides, expected_rectangle, expected_width, expected_style",
    [
        (
            {"line_offset": Decimal("2")},
            (12.0, 22.0, 26.0, 36.0, 0.0, 0.0, 0.0, 0.0),
            CDR_HAIRLINE,
            ("outline-style", 2, (1.0, 1.0)),
        ),
        (
            {"line_style": LineStyle.SOLID},
            (11.5, 21.5, 27.0, 37.0, 0.0, 0.0, 0.0, 0.0),
            CDR_HAIRLINE,
            ("outline-style", 1, (1.0,)),
        ),
        (
            {"line_thickness": Decimal("0.25")},
            (11.5, 21.5, 27.0, 37.0, 0.0, 0.0, 0.0, 0.0),
            0.25,
            ("outline-style", 2, (1.0, 1.0)),
        ),
        (
            {"line_radius": Decimal("1")},
            (11.5, 21.5, 27.0, 37.0, 1.0, 1.0, 1.0, 1.0),
            CDR_HAIRLINE,
            ("outline-style", 2, (1.0, 1.0)),
        ),
    ],
)
def test_individual_line_overrides(
    overrides, expected_rectangle, expected_width, expected_style
):
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for("30", "40", **overrides)
    )

    assert outcome.state is CreationState.SUCCESS
    assert ("CreateRectangle2", expected_rectangle, {}) in calls
    assert ("Width", expected_width) in calls
    assert ("Style", expected_style) in calls


def test_cut_line_enabled_creates_second_named_red_hairline_rectangle():
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for("30", "40", cut_line=True,
                    cut_line_radius=Decimal("2"))
    )

    assert outcome.state is CreationState.SUCCESS
    assert ("CreateRectangle2",
            (10.0, 20.0, 30.0, 40.0, 2.0, 2.0, 2.0, 2.0),
            {}) in calls
    assert ("Width", CDR_HAIRLINE) in calls
    assert ("RGBAssign", (255, 0, 0), {}) in calls
    assert ("Name", "CUT_LINE") in calls
    assert ("Name", "SEWING_LINE") in calls


def test_cut_line_disabled_creates_only_sewing_line():
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)

    CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for("30", "40")
    )

    rectangles = [call for call in calls
                  if call[0] == "CreateRectangle2"]
    assert len(rectangles) == 1


def test_dispatch_failure_is_confirmed_not_created_without_create_call():
    calls = []
    com_client = ComClient(dispatch_error=RuntimeError("COM unavailable"))

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for()
    )

    assert outcome.state is CreationState.NOT_CREATED
    assert com_client.calls == [
        ("Dispatch", ("CorelDRAW.Application",), {}),
    ]


def test_create_document_failure_is_unknown():
    calls = []
    document = Document(calls)
    application = Application(calls, document, create_error=RuntimeError("failed"))
    com_client = ComClient(application)

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for()
    )

    assert outcome.state is CreationState.UNKNOWN
    assert outcome.document_id is None


def test_failure_after_document_creation_is_partial_and_keeps_document_open():
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)
    document.ActivePage.setsize_error = RuntimeError("page setup failed")

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for()
    )

    assert outcome.state is CreationState.PARTIAL
    assert outcome.document_id == "Graphic1"
    assert not any(call[0] in ("Save", "SaveAs", "SaveAsCopy",
                               "Close", "Delete") for call in calls)


def test_partial_with_unknown_identity_does_not_guess_document():
    calls = []
    document = Document(calls, name="")
    application = Application(calls, document)
    com_client = ComClient(application)
    document.ActivePage.setsize_error = RuntimeError("page setup failed")

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for()
    )

    assert outcome.state is CreationState.PARTIAL
    assert outcome.document_id is None
    assert "identity" in outcome.message


def test_adapter_never_exposes_save_close_or_delete_methods():
    adapter = CorelDrawDocumentCreation(com_client=ComClient())

    for forbidden in ("Save", "SaveAs", "SaveAsCopy", "Close", "Delete"):
        assert not hasattr(adapter, forbidden)
