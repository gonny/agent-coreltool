import struct
import sys
from decimal import Decimal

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
    shape = find_shape_by_name(page, "SEWING_LINE")
    assert shape is not None
    assert abs(shape.SizeWidth - 27.0) <= 0.01
    assert abs(shape.SizeHeight - 37.0) <= 0.01
    assert_hairline(shape)
    assert_stitch_line_offset(shape, page, 1.5)
    assert_dimensions(page)
    assert_default_shapes(page)


@pytest.mark.parametrize(
    "offset,style,thickness,radius",
    [
        (Decimal("2"), "dashed", None, Decimal("0")),
        (Decimal("1.5"), "solid", None, Decimal("0")),
        (Decimal("1.5"), "dashed", Decimal("0.25"), Decimal("0")),
        (Decimal("1.5"), "dashed", None, Decimal("1")),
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
    shape = find_shape_by_name(document.ActivePage, "SEWING_LINE")
    assert shape is not None
    assert abs(
        Decimal(str(shape.SizeWidth))
        - (Decimal("30") - Decimal("2") * offset)
    ) <= Decimal("0.01")
    assert abs(
        Decimal(str(shape.SizeHeight))
        - (Decimal("40") - Decimal("2") * offset)
    ) <= Decimal("0.01")
    assert_stitch_line_offset(shape, document.ActivePage, float(offset))
    if thickness is None:
        assert_hairline(shape)
    else:
        assert shape.Outline.Width == pytest.approx(float(thickness), abs=0.01)
    assert_stroke(shape, style)
    assert_radius(shape, float(radius))
    assert shape.Fill.Type == 0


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
    shape = find_shape_by_name(page, "SEWING_LINE")
    assert shape is not None
    assert_stitch_line_offset(shape, page, 1.5)
    assert_dimensions(page)
    assert_default_shapes(page)


def test_real_slice_002_dimensions_holes_center_and_sides(corel_client):
    from agent_coreltool.adapters.coreldraw_document_creation import (
        CorelDrawDocumentCreation,
    )
    from agent_coreltool.application.create_page import (
        CreatePageCommand,
        CreatePageUseCase,
    )
    from agent_coreltool.domain.page import SewingShape
    from agent_coreltool.ports.document_creation import CreationState

    outcome = CreatePageUseCase(
        CorelDrawDocumentCreation(com_client=corel_client)
    ).execute(CreatePageCommand(
        "20",
        "50",
        holes=True,
        center_line=True,
        sewing_shape=SewingShape.SIDES,
    ))
    assert outcome.state is CreationState.SUCCESS

    application = corel_client.Dispatch("CorelDRAW.Application")
    page = application.ActiveDocument.ActivePage
    assert_dimensions(page)
    bottom_hole = find_shape_by_name(page, "HOLE_BOTTOM")
    top_hole = find_shape_by_name(page, "HOLE_TOP")
    center_line = find_shape_by_name(page, "CENTER_LINE")
    left_sewing = find_shape_by_name(page, "SEWING_LINE_LEFT")
    right_sewing = find_shape_by_name(page, "SEWING_LINE_RIGHT")

    for shape in (bottom_hole, top_hole):
        assert_hole(shape)

    page_x, page_y, page_width, page_height = page.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    bottom_x, bottom_y, bottom_width, bottom_height = bottom_hole.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    top_x, top_y, top_width, top_height = top_hole.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    assert abs(bottom_width - 2.5) <= 0.01
    assert abs(bottom_height - 2.5) <= 0.01
    assert abs(top_width - 2.5) <= 0.01
    assert abs(top_height - 2.5) <= 0.01
    assert abs((bottom_x + bottom_width / 2.0 - (page_x + page_width / 2.0))) <= 0.01
    assert abs((top_x + top_width / 2.0 - (page_x + page_width / 2.0))) <= 0.01
    assert abs((bottom_y + bottom_height / 2.0 - page_y) - 3.25) <= 0.01
    assert abs((page_y + page_height - (top_y + top_height / 2.0)) - 3.25) <= 0.01

    center_x, center_y, center_width, center_height = (
        center_line.GetBoundingBox(0.0, 0.0, 0.0, 0.0)
    )
    assert abs(center_x - page_x) <= 0.01
    assert abs(center_width - page_width) <= 0.01
    assert abs(center_y - (page_y + page_height / 2.0)) <= 0.01
    assert_hairline(center_line)

    left_sewing_x, left_sewing_y, _, left_sewing_height = (
        left_sewing.GetBoundingBox(0.0, 0.0, 0.0, 0.0)
    )
    right_sewing_x, _, _, _ = right_sewing.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    assert abs(left_sewing_x - (page_x + 1.5)) <= 0.01
    assert abs(right_sewing_x - (page_x + page_width - 1.5)) <= 0.01
    assert abs(left_sewing_height - 47.0) <= 0.01
    assert abs(left_sewing_y - (page_y + 1.5)) <= 0.01
    for shape in (left_sewing, right_sewing, center_line):
        assert_hairline(shape)
        assert_stroke(shape, "dashed")
    assert right_sewing.SizeHeight == pytest.approx(47, abs=0.01)
    assert right_sewing.GetBoundingBox(0., 0., 0., 0.)[1] == pytest.approx(page_y + 1.5, abs=0.01)
    assert "SEWING_LINE" not in shape_names(page)


def test_real_slice_002_holes_landscape_orientation(corel_client):
    from agent_coreltool.adapters.coreldraw_document_creation import (
        CorelDrawDocumentCreation,
    )
    from agent_coreltool.application.create_page import (
        CreatePageCommand,
        CreatePageUseCase,
    )
    from agent_coreltool.ports.document_creation import CreationState

    outcome = CreatePageUseCase(
        CorelDrawDocumentCreation(com_client=corel_client)
    ).execute(CreatePageCommand(
        "50",
        "20",
        holes=True,
    ))
    assert outcome.state is CreationState.SUCCESS

    application = corel_client.Dispatch("CorelDRAW.Application")
    page = application.ActiveDocument.ActivePage
    left_hole = find_shape_by_name(page, "HOLE_LEFT")
    right_hole = find_shape_by_name(page, "HOLE_RIGHT")

    assert left_hole is not None
    assert right_hole is not None

    page_x, page_y, page_width, page_height = page.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    left_x, left_y, left_width, left_height = left_hole.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    right_x, right_y, right_width, right_height = right_hole.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    assert abs(left_width - 2.5) <= 0.01
    assert abs(left_height - 2.5) <= 0.01
    assert abs(right_width - 2.5) <= 0.01
    assert abs(right_height - 2.5) <= 0.01
    assert abs((left_x + left_width / 2.0 - page_x) - 3.25) <= 0.01
    assert abs((page_x + page_width - (right_x + right_width / 2.0)) - 3.25) <= 0.01
    assert abs((left_y + left_height / 2.0) - (page_y + page_height / 2.0)) <= 0.01
    assert abs((right_y + right_height / 2.0) - (page_y + page_height / 2.0)) <= 0.01
    assert_dimensions(page)
    assert_hole(left_hole)
    assert_hole(right_hole)


def test_real_cut_line_enabled_and_disabled(corel_client):
    from agent_coreltool.adapters.coreldraw_document_creation import (
        CorelDrawDocumentCreation,
    )
    from agent_coreltool.application.create_page import (
        CreatePageCommand,
        CreatePageUseCase,
    )
    from agent_coreltool.ports.document_creation import CreationState

    enabled = CreatePageUseCase(
        CorelDrawDocumentCreation(com_client=corel_client)
    ).execute(CreatePageCommand(
        "30", "40", cut_line=True, cut_line_radius=Decimal("2")
    ))
    assert enabled.state is CreationState.SUCCESS
    application = corel_client.Dispatch("CorelDRAW.Application")
    page = application.ActiveDocument.ActivePage
    sewing_shape = find_shape_by_name(page, "SEWING_LINE")
    cut_shape = find_shape_by_name(page, "CUT_LINE")
    assert cut_shape.Name == "CUT_LINE"
    assert sewing_shape.Name == "SEWING_LINE"
    assert_hairline(cut_shape)
    assert_stroke(cut_shape, "solid")
    assert_radius(cut_shape, 2)
    assert cut_shape.Fill.Type == 0
    assert cut_shape.Outline.Color.RGBRed == 255
    assert cut_shape.Outline.Color.RGBGreen == 0
    assert cut_shape.Outline.Color.RGBBlue == 0
    assert abs(cut_shape.SizeWidth - 30.0) <= 0.01
    assert abs(cut_shape.SizeHeight - 40.0) <= 0.01
    page_x, page_y, page_width, page_height = page.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    cut_x, cut_y, cut_width, cut_height = cut_shape.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    assert abs(cut_x - page_x) <= 0.01
    assert abs(cut_y - page_y) <= 0.01
    assert abs(cut_width - page_width) <= 0.01
    assert abs(cut_height - page_height) <= 0.01

    disabled = CreatePageUseCase(
        CorelDrawDocumentCreation(com_client=corel_client)
    ).execute(CreatePageCommand("30", "40"))
    assert disabled.state is CreationState.SUCCESS
    page = application.ActiveDocument.ActivePage
    assert_default_shapes(page)


def find_shape_by_name(page, name):
    for index in range(1, page.Shapes.Count + 1):
        shape = page.Shapes.Item(index)
        if shape.Name == name:
            return shape
    raise AssertionError(f"Shape not found by Name: {name}")


def assert_hairline(shape):
    assert abs(float(shape.Outline.Width) - 0.0762) <= 0.01


def shape_names(page):
    return [page.Shapes.Item(i).Name for i in range(1, page.Shapes.Count + 1)]


def assert_default_shapes(page):
    assert sorted(shape_names(page)) == [
        "DIMENSION_ANCHOR", "DIMENSION_HEIGHT", "DIMENSION_WIDTH", "SEWING_LINE"
    ]


def assert_stroke(shape, style):
    outline = shape.Outline
    assert outline.Type != 0
    pattern = outline.Style
    if style == "dashed":
        assert outline.AdjustDashes == 2
        assert pattern.DashCount == 1
        assert pattern.DashLength(1) == pytest.approx(11, abs=0.01)
        assert pattern.GapLength(1) == pytest.approx(11, abs=0.01)
    else:
        assert outline.AdjustDashes != 2
        assert all(pattern.GapLength(i) == 0 for i in range(1, pattern.DashCount + 1))


def assert_radius(shape, radius):
    rectangle = shape.Rectangle
    for value in (rectangle.RadiusUpperLeft, rectangle.RadiusUpperRight,
                  rectangle.RadiusLowerLeft, rectangle.RadiusLowerRight):
        assert value == pytest.approx(radius, abs=0.01)


def assert_hole(shape):
    assert_hairline(shape)
    assert_stroke(shape, "solid")
    assert shape.Fill.Type == 0
    color = shape.Outline.Color
    assert (color.RGBRed, color.RGBGreen, color.RGBBlue) == (0, 0, 0)


def assert_dimensions(page):
    x, y, width, height = page.GetBoundingBox(0., 0., 0., 0.)
    anchor = find_shape_by_name(page, "DIMENSION_ANCHOR")
    assert anchor.Fill.Type == 0 and anchor.Outline.Type == 0
    assert anchor.GetBoundingBox(0., 0., 0., 0.) == pytest.approx((x, y, width, height), abs=0.01)
    for axis, name, size in [(0, "DIMENSION_WIDTH", width), (1, "DIMENSION_HEIGHT", height)]:
        dimension = find_shape_by_name(page, name).Dimension
        assert dimension.Linear.Type == axis
        assert dimension.Linear.Units == 15
        assert dimension.Linear.Style == 0
        assert dimension.ShowUnits and dimension.Precision == 2
        label = dimension.TextShape
        story = label.Text.Story
        assert story.Size == pytest.approx(6, abs=0.01)
        assert "".join(story.Text.split()) == f"{size:.2f}mm".replace(".", ",")
        tx, ty, tw, th = label.GetBoundingBox(0., 0., 0., 0.)
        if axis == 0:
            assert ty + th < y
        else:
            assert tx + tw < x


def assert_stitch_line_offset(shape, page, offset):
    page_x, page_y, page_width, page_height = page.GetBoundingBox(
        0.0, 0.0, 0.0, 0.0
    )
    x, y, width, height = shape.GetBoundingBox(0.0, 0.0, 0.0, 0.0)
    assert abs(x - (page_x + offset)) <= 0.01
    assert abs(y - (page_y + offset)) <= 0.01
    assert abs((x + width) - (page_x + page_width - offset)) <= 0.01
    assert abs((y + height) - (page_y + page_height - offset)) <= 0.01
