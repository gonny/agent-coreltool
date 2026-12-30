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
        self.AdjustDashes = None
        self.Color = Color(calls)

    def __setattr__(self, name, value):
        if name in ("Width", "Style", "AdjustDashes"):
            calls = getattr(self, "calls", None)
            if calls is not None and value is not None:
                calls.append((name, value))
        super().__setattr__(name, value)

    def SetNoOutline(self):
        self.calls.append(("SetNoOutline", (), {}))


class SnapPoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class SnapPoints:
    def __init__(self, calls):
        self.calls = calls

    def AddUserSnapPoint(self, x, y):
        self.calls.append(("AddUserSnapPoint", (x, y), {}))
        return SnapPoint(x, y)


class Shape:
    def __init__(self, calls):
        self.calls = calls
        self.Outline = Outline(calls)
        self.Fill = Fill(calls)
        self.Name = None
        self.Text = Text(calls)
        self.SnapPoints = SnapPoints(calls)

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


class FontProperties:
    def __init__(self, calls):
        self.calls = calls
        self.Size = None

    def __setattr__(self, name, value):
        if name == "Size":
            calls = getattr(self, "calls", None)
            if calls is not None and value is not None:
                calls.append(("TextSize", value))
        super().__setattr__(name, value)


class Text:
    def __init__(self, calls):
        self.calls = calls
        self.FontProperties = FontProperties(calls)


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

    def CreateLineSegment(self, x1, y1, x2, y2):
        self.calls.append((
            "CreateLineSegment",
            (x1, y1, x2, y2),
            {},
        ))
        return Shape(self.calls)

    def CreateEllipse2(self, center_x, center_y, radius_1, radius_2):
        self.calls.append((
            "CreateEllipse2",
            (center_x, center_y, radius_1, radius_2),
            {},
        ))
        return Shape(self.calls)

    def CreateArtisticText(self, x, y, text):
        self.calls.append((
            "CreateArtisticText",
            (x, y, text),
            {},
        ))
        return Shape(self.calls)

    def CreateLinearDimension(
        self,
        dimension_type,
        point1,
        point2,
        *args,
        **kwargs,
    ):
        self.calls.append((
            "CreateLinearDimension",
            (dimension_type, point1, point2, *args),
            kwargs,
        ))
        shape = Shape(self.calls)
        shape.Dimension = None
        return shape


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
        shape=command.sewing_shape,
    )
    from agent_coreltool.domain.page import (
        CenterLine,
        CreatePageRequest,
        CutLine,
        HoleSettings,
    )
    cut_line = (
        CutLine(page, radius_mm=overrides.pop("cut_line_radius", Decimal("0")))
        if overrides.pop("cut_line", False)
        else None
    )
    holes = (
        HoleSettings(
            page,
            diameter_mm=overrides.pop(
                "hole_diameter",
                Decimal("2.5"),
            ),
            offset_mm=overrides.pop(
                "hole_offset",
                Decimal("3.25"),
            ),
        )
        if overrides.pop("holes", False)
        else None
    )
    center_line = (
        CenterLine()
        if overrides.pop("center_line", False)
        else None
    )
    return CreatePageRequest(page, line, cut_line, holes, center_line)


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
    assert ("CreateDocument", (), {}) in calls
    assert ("Unit", (CDR_MILLIMETER,), {}) in calls
    assert ("SetSize", (30.0, 40.0), {}) in calls
    assert ("GetBoundingBox", (0.0, 0.0, 0.0, 0.0), {}) in calls
    assert ("CreateRectangle2",
            (11.5, 21.5, 27.0, 37.0, 0.0, 0.0, 0.0, 0.0),
            {}) in calls
    assert ("CreateOutlineStyle", (1, 11.0, 11.0), {}) in calls
    assert ("Width", CDR_HAIRLINE) in calls
    assert ("ApplyNoFill", (), {}) in calls
    assert ("Name", "SEWING_LINE") in calls
    assert ("Name", "DIMENSION_ANCHOR") in calls
    assert ("Name", "DIMENSION_WIDTH") in calls
    assert ("Name", "DIMENSION_HEIGHT") in calls
    linear_calls = [call for call in calls
                    if call[0] == "CreateLinearDimension"]
    assert len(linear_calls) == 2
    assert linear_calls[0][1][0] == 0
    assert linear_calls[1][1][0] == 1
    assert linear_calls[0][1][19] == "Arial"
    assert linear_calls[0][1][20] == 6
    assert linear_calls[1][1][19] == "Arial"
    assert linear_calls[1][1][20] == 6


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
            ("outline-style", 1, (11.0, 11.0)),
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
            ("outline-style", 1, (11.0, 11.0)),
        ),
        (
            {"line_radius": Decimal("1")},
            (11.5, 21.5, 27.0, 37.0, 1.0, 1.0, 1.0, 1.0),
            CDR_HAIRLINE,
            ("outline-style", 1, (11.0, 11.0)),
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
    assert len(rectangles) == 2
    assert ("Name", "DIMENSION_ANCHOR") in calls
    assert ("Name", "SEWING_LINE") in calls
    assert not any(call == ("Name", "CUT_LINE") for call in calls)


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


def test_slice_002_elements_preserve_cut_line():
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for(
            "20",
            "50",
            sewing_shape="sides",
            holes=True,
            center_line=True,
            cut_line=True,
            cut_line_radius=Decimal("2"),
        )
    )
    assert outcome.state is CreationState.SUCCESS
    assert ("CreateRectangle2",
            (10.0, 20.0, 20.0, 50.0, 2.0, 2.0, 2.0, 2.0),
            {}) in calls
    assert ("RGBAssign", (255, 0, 0), {}) in calls
    assert ("Name", "CUT_LINE") in calls
    assert ("Name", "HOLE_BOTTOM") in calls
    assert ("Name", "HOLE_TOP") in calls
    assert ("Name", "CENTER_LINE") in calls


def test_wider_page_hole_orientation_and_names():
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for(
            "50",
            "20",
            holes=True,
        )
    )
    assert outcome.state is CreationState.SUCCESS
    assert ("CreateEllipse2", (13.25, 30.0, 1.25, 1.25), {}) in calls
    assert ("CreateEllipse2", (56.75, 30.0, 1.25, 1.25), {}) in calls
    assert ("Name", "HOLE_LEFT") in calls
    assert ("Name", "HOLE_RIGHT") in calls


def test_taller_than_wide_holes_for_shorter_edges():
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for(
            "30",
            "10",
            holes=True,
        )
    )
    assert outcome.state is CreationState.SUCCESS
    assert ("CreateEllipse2", (13.25, 25.0, 1.25, 1.25), {}) in calls
    assert ("CreateEllipse2", (36.75, 25.0, 1.25, 1.25), {}) in calls
    assert ("Name", "HOLE_LEFT") in calls
    assert ("Name", "HOLE_RIGHT") in calls


def test_slice_002_sides_holes_and_center_line_mapping():
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for(
            "20",
            "50",
            sewing_shape="sides",
            holes=True,
            hole_diameter=Decimal("2.5"),
            hole_offset=Decimal("3.25"),
            center_line=True,
        )
    )

    assert outcome.state is CreationState.SUCCESS
    assert ("CreateLineSegment",
            (12.0, 21.5, 12.0, 68.5),
            {}) in calls
    assert ("CreateLineSegment",
            (28.0, 21.5, 28.0, 68.5),
            {}) in calls
    assert ("CreateEllipse2", (20.0, 23.25, 1.25, 1.25), {}) in calls
    assert ("CreateEllipse2", (20.0, 66.75, 1.25, 1.25), {}) in calls
    assert ("Name", "HOLE_BOTTOM") in calls
    assert ("Name", "HOLE_TOP") in calls
    assert ("Name", "CENTER_LINE") in calls


def test_fixed_dashes_are_set_for_dashed_sewing_and_center_only():
    calls = []
    document = Document(calls)
    application = Application(calls, document)
    com_client = ComClient(application)

    outcome = CorelDrawDocumentCreation(com_client=com_client).create_document(
        request_for(
            "20",
            "50",
            sewing_shape="sides",
            holes=True,
            center_line=True,
            cut_line=True,
        )
    )

    assert outcome.state is CreationState.SUCCESS
    assert calls.count(("AdjustDashes", 2)) == 3
    assert ("Name", "SEWING_LINE_LEFT") in calls
    assert ("Name", "SEWING_LINE_RIGHT") in calls
    assert ("Name", "CENTER_LINE") in calls
    assert ("Name", "CUT_LINE") in calls
    adjust_indexes = [
        index for index, call in enumerate(calls)
        if call == ("AdjustDashes", 2)
    ]
    assert len(adjust_indexes) == 3
    left_name_index = calls.index(("Name", "SEWING_LINE_LEFT"))
    right_name_index = calls.index(("Name", "SEWING_LINE_RIGHT"))
    center_name_index = calls.index(("Name", "CENTER_LINE"))
    assert adjust_indexes[0] < left_name_index < adjust_indexes[1]
    assert adjust_indexes[1] < right_name_index < adjust_indexes[2]
    assert adjust_indexes[2] < center_name_index


@pytest.mark.parametrize("width,height,centers", [
    ("30", "8", [(3.25, 4), (26.75, 4)]),
    ("8", "30", [(4, 3.25), (4, 26.75)]),
])
def test_narrow_page_hole_centers(width, height, centers):
    calls = []
    client = ComClient(Application(calls, Document(calls)))
    outcome = CorelDrawDocumentCreation(com_client=client).create_document(
        request_for(width, height, holes=True)
    )
    assert outcome.state is CreationState.SUCCESS
    # The fake page origin is (10, 20) mm.
    for x, y in centers:
        assert ("CreateEllipse2", (10 + x, 20 + y, 1.25, 1.25), {}) in calls
