from decimal import Decimal

import pytest

from agent_coreltool.domain.page import (
    HoleSettings,
    CutLine,
    LineStyle,
    LineThickness,
    PageDimensions,
    StitchLine,
    SewingShape,
    ValidationError,
)


def test_verified_30_by_40_example_and_wider_than_tall():
    portrait = PageDimensions("30", "40")
    landscape = PageDimensions("50", "20")
    assert portrait.width_mm == Decimal("30")
    assert portrait.height_mm == Decimal("40")
    assert landscape.width_mm == Decimal("50")
    assert landscape.height_mm == Decimal("20")


def test_cm_is_converted_exactly_to_mm():
    page = PageDimensions("3", "4", "cm", "cm")
    assert page.width_mm == Decimal("30")
    assert page.height_mm == Decimal("40")


@pytest.mark.parametrize("width,height", [
    ("0", "40"),
    ("-1", "40"),
    ("NaN", "40"),
    ("Infinity", "40"),
])
def test_invalid_dimensions_are_rejected(width, height):
    with pytest.raises(ValidationError):
        PageDimensions(width, height)


def test_default_stitch_line_preserves_approved_values():
    line = StitchLine(PageDimensions("30", "40"))
    assert line.offset_mm == Decimal("1.5")
    assert line.style is LineStyle.DASHED
    assert line.thickness.is_hairline
    assert line.radius_mm == Decimal("0")


def test_individual_overrides_preserve_other_defaults():
    page = PageDimensions("30", "40")
    offset = StitchLine(page, offset_mm="2")
    style = StitchLine(page, style=LineStyle.SOLID)
    thickness = StitchLine(page, thickness=LineThickness.of("0.25"))
    radius = StitchLine(page, radius_mm="1")
    assert (offset.offset_mm, offset.style, offset.thickness.is_hairline,
            offset.radius_mm) == (Decimal("2"), LineStyle.DASHED, True, Decimal("0"))
    assert (style.offset_mm, style.style, style.thickness.is_hairline,
            style.radius_mm) == (Decimal("1.5"), LineStyle.SOLID, True, Decimal("0"))
    assert thickness.thickness.value_mm == Decimal("0.25")
    assert radius.radius_mm == Decimal("1")


def test_unprocessable_geometry_is_rejected():
    page = PageDimensions("30", "40")
    with pytest.raises(ValidationError):
        StitchLine(page, offset_mm="15")
    with pytest.raises(ValidationError):
        StitchLine(page, radius_mm="20")


def test_geometry_tolerance_does_not_round_input():
    page = PageDimensions("30", "40")
    line = StitchLine(page, offset_mm="1.505")
    assert line.offset_mm == Decimal("1.505")


def test_unsupported_thickness_object_is_rejected():
    page = PageDimensions("30", "40")
    with pytest.raises(ValidationError):
        StitchLine(page, thickness="0.25")


def test_large_decimal_is_not_silently_rounded():
    page = PageDimensions("123456789012345678901234567890", "40")
    assert page.width_mm.as_tuple().digits == tuple(
        int(digit) for digit in "123456789012345678901234567890"
    )


def test_cut_line_radius_defaults_to_zero_and_rejects_invalid_values():
    page = PageDimensions("30", "40")
    cut_line = CutLine(page)
    assert cut_line.radius_mm == Decimal("0")
    with pytest.raises(ValidationError):
        CutLine(page, radius_mm="-1")
    with pytest.raises(ValidationError):
        CutLine(page, radius_mm="20")


def test_side_sewing_default_and_geometry_validation():
    page = PageDimensions("30", "40")
    line = StitchLine(
        page,
        offset_mm=None,
        shape=SewingShape.SIDES,
    )
    assert line.shape is SewingShape.SIDES
    assert line.offset_mm == Decimal("1.5")
    assert StitchLine(page, shape=SewingShape.SIDES).offset_mm == line.offset_mm

    wide_line = StitchLine(
        PageDimensions("100", "20"),
        offset_mm="11",
        shape=SewingShape.SIDES,
    )
    assert wide_line.offset_mm == Decimal("11")

    with pytest.raises(ValidationError):
        StitchLine(
            PageDimensions("30", "2"),
            offset_mm="2",
            shape=SewingShape.SIDES,
        )
    with pytest.raises(ValidationError):
        StitchLine(
            page,
            offset_mm="2",
            radius_mm="1",
            shape=SewingShape.SIDES,
        )


def test_holes_defaults_and_invalid_parameters():
    page = PageDimensions("20", "50")
    holes = HoleSettings(page)
    assert holes.diameter_mm == Decimal("2.5")
    assert holes.offset_mm == Decimal("3.25")

    with pytest.raises(ValidationError):
        HoleSettings(page, diameter_mm="0")
    with pytest.raises(ValidationError):
        HoleSettings(page, offset_mm="-1")
    with pytest.raises(ValidationError):
        HoleSettings(page, offset_mm="1")
    with pytest.raises(ValidationError):
        HoleSettings(PageDimensions("30", "30"))


@pytest.mark.parametrize("width,height", [("9", "2.5"), ("2.5", "9")])
def test_holes_can_touch_each_other_and_page_edges(width, height):
    HoleSettings(PageDimensions(width, height))


@pytest.mark.parametrize("width,height", [
    ("30", "2.49"), ("2.49", "30"),  # Diameter exceeds the shorter side.
    ("8.99", "8"), ("8", "8.99"),  # Circles overlap along the longer side.
])
def test_holes_must_fit_on_both_axes(width, height):
    with pytest.raises(ValidationError):
        HoleSettings(PageDimensions(width, height))


@pytest.mark.parametrize("portrait", [True, False])
@pytest.mark.parametrize("long,short,inset,valid", [
    ("10.99", "5", "4", False), ("11", "5", "4", True), ("11.01", "5", "4", True),
    ("20", "2.99", "4", False), ("20", "3", "4", True), ("20", "3.01", "4", True),
    ("20", "5", "1.49", False), ("20", "5", "1.5", True), ("20", "5", "1.51", True),
])
def test_custom_hole_boundaries(portrait, long, short, inset, valid):
    page = PageDimensions(short, long) if portrait else PageDimensions(long, short)
    if valid:
        holes = HoleSettings(page, diameter_mm="3", offset_mm=inset)
        assert holes.diameter_mm == 3 and holes.offset_mm == Decimal(inset)
    else:
        with pytest.raises(ValidationError):
            HoleSettings(page, diameter_mm="3", offset_mm=inset)
