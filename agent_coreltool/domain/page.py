from decimal import Decimal, InvalidOperation
from enum import Enum
from fractions import Fraction
from math import isfinite
from typing import Union


Number = Union[Decimal, str, int]


class ValidationError(ValueError):
    """A page or stitch-line input cannot be used safely."""


class Unit(str, Enum):
    MM = "mm"
    CM = "cm"


def finite_decimal(value: Number, name: str) -> Decimal:
    if isinstance(value, bool) or isinstance(value, float):
        raise ValidationError(f"{name} must be an unambiguous decimal number")
    try:
        result = value if isinstance(value, Decimal) else Decimal(str(value).strip())
    except (InvalidOperation, AttributeError):
        raise ValidationError(f"{name} must be an unambiguous decimal number")
    if not result.is_finite():
        raise ValidationError(f"{name} must be a finite number")
    return result


def unit_from(value: Union[Unit, str], name: str) -> Unit:
    if isinstance(value, Unit):
        return value
    try:
        return Unit(str(value).strip().lower())
    except (TypeError, ValueError):
        raise ValidationError(f"{name} must be mm or cm")


def millimetres(value: Number, unit: Union[Unit, str], name: str) -> Decimal:
    number = finite_decimal(value, name)
    parsed_unit = unit_from(unit, f"{name} unit")
    if parsed_unit is Unit.MM:
        return number
    sign, digits, exponent = number.as_tuple()
    return Decimal((sign, digits, exponent + 1))


def drawing_number(value: Decimal) -> float:
    number = float(value)
    if not isfinite(number) or (value and not number):
        raise ValidationError("measurement cannot be represented for drawing")
    return number


def exact_fraction(value: Decimal) -> Fraction:
    # Avoid expanding exponents outside the drawing number range.
    drawing_number(value)
    return Fraction(value)


def twice(value: Decimal) -> Fraction:
    return exact_fraction(value) * 2


class PageDimensions:
    def __init__(self, width: Number, height: Number,
                 width_unit: Union[Unit, str] = Unit.MM,
                 height_unit: Union[Unit, str] = Unit.MM):
        width_mm = millimetres(width, width_unit, "width")
        height_mm = millimetres(height, height_unit, "height")
        if width_mm <= 0:
            raise ValidationError("width must be greater than zero")
        if height_mm <= 0:
            raise ValidationError("height must be greater than zero")
        self.width_mm = width_mm
        self.height_mm = height_mm

    def __repr__(self) -> str:
        return f"PageDimensions(width_mm={self.width_mm}, height_mm={self.height_mm})"


class LineStyle(str, Enum):
    DASHED = "dashed"
    SOLID = "solid"


class SewingShape(str, Enum):
    RECTANGLE = "rectangle"
    SIDES = "sides"


class LineThickness:
    def __init__(self, millimetres: Number = None):
        if millimetres is None:
            self.is_hairline = True
            self.value_mm = None
        else:
            value = finite_decimal(millimetres, "line thickness")
            if value < 0:
                raise ValidationError("line thickness must be greater than or equal to zero")
            self.is_hairline = value == 0
            self.value_mm = None if self.is_hairline else value

    @classmethod
    def hairline(cls) -> "LineThickness":
        return cls()

    @classmethod
    def of(cls, value: Number) -> "LineThickness":
        return cls(value)


class StitchLine:
    def __init__(self, page: PageDimensions, offset_mm: Number = None,
                 style: Union[LineStyle, str] = LineStyle.DASHED,
                 thickness: LineThickness = None,
                 radius_mm: Number = Decimal("0"),
                 shape: Union[SewingShape, str] = SewingShape.RECTANGLE):
        if isinstance(shape, SewingShape):
            parsed_shape = shape
        else:
            try:
                parsed_shape = SewingShape(str(shape).strip().lower())
            except (TypeError, ValueError):
                raise ValidationError("unsupported sewing shape")

        if offset_mm is None:
            offset_mm = Decimal("1.5")
        offset = finite_decimal(offset_mm, "line offset")
        if offset < 0:
            raise ValidationError("line offset must be greater than or equal to zero")
        if parsed_shape is SewingShape.SIDES:
            if twice(offset) >= exact_fraction(page.width_mm):
                raise ValidationError(
                    "line offset makes the side sewing lines geometrically inoperable")
            if exact_fraction(page.height_mm) <= 3:
                raise ValidationError(
                    "side sewing lines require page height greater than 3 mm")
        elif twice(offset) >= min(
                exact_fraction(page.width_mm),
                exact_fraction(page.height_mm)):
            raise ValidationError(
                "line offset makes the stitch line geometrically inoperable")

        if isinstance(style, LineStyle):
            parsed_style = style
        else:
            try:
                parsed_style = LineStyle(str(style).strip().lower())
            except (TypeError, ValueError):
                raise ValidationError("unsupported line style")

        if thickness is None:
            parsed_thickness = LineThickness.hairline()
        elif isinstance(thickness, LineThickness):
            parsed_thickness = thickness
        else:
            raise ValidationError("unsupported line thickness")

        radius = finite_decimal(radius_mm, "line radius")
        if radius < 0:
            raise ValidationError("line radius must be greater than or equal to zero")
        if parsed_shape is SewingShape.SIDES and radius != 0:
            raise ValidationError(
                "line radius is not supported for side sewing lines")
        line_width = exact_fraction(page.width_mm) - twice(offset)
        line_height = exact_fraction(page.height_mm) - twice(offset)
        if (
            parsed_shape is SewingShape.RECTANGLE
            and exact_fraction(radius) * 2 > min(line_width, line_height)
        ):
            raise ValidationError("line radius exceeds half of the shorter line side")

        self.offset_mm = offset
        self.style = parsed_style
        self.thickness = parsed_thickness
        self.radius_mm = radius
        self.shape = parsed_shape


class CutLine:
    def __init__(self, page: PageDimensions,
                 radius_mm: Number = Decimal("0")):
        radius = finite_decimal(radius_mm, "cut line radius")
        if radius < 0:
            raise ValidationError(
                "cut line radius must be greater than or equal to zero")
        if exact_fraction(radius) * 2 > min(
                exact_fraction(page.width_mm),
                exact_fraction(page.height_mm)):
            raise ValidationError(
                "cut line radius exceeds half of the shorter page side")
        self.radius_mm = radius


class HoleSettings:
    def __init__(self, page: PageDimensions,
                 diameter_mm: Number = Decimal("2.5"),
                 offset_mm: Number = Decimal("3.25")):
        if page.width_mm == page.height_mm:
            raise ValidationError(
                "hole orientation is not defined for a square page")
        diameter = finite_decimal(diameter_mm, "hole diameter")
        offset = finite_decimal(offset_mm, "hole offset")
        if diameter <= 0:
            raise ValidationError("hole diameter must be greater than zero")
        if offset < 0:
            raise ValidationError(
                "hole offset must be greater than or equal to zero")
        if exact_fraction(offset) < exact_fraction(diameter) / 2:
            raise ValidationError(
                "hole offset must leave the whole circle inside the page")
        short_side, long_side = sorted((page.width_mm, page.height_mm))
        if diameter > short_side:
            raise ValidationError("hole diameter exceeds the shorter page side")
        if twice(offset) + exact_fraction(diameter) > exact_fraction(long_side):
            raise ValidationError("holes do not fit along the longer page side")
        self.diameter_mm = diameter
        self.offset_mm = offset


class CenterLine:
    pass


class CreatePageRequest:
    def __init__(self, page: PageDimensions, stitch_line: StitchLine,
                 cut_line: CutLine = None,
                 holes: HoleSettings = None,
                 center_line: CenterLine = None):
        self.page = page
        self.stitch_line = stitch_line
        self.cut_line = cut_line
        self.holes = holes
        self.center_line = center_line
        self._validate_drawing_geometry()

    def _validate_drawing_geometry(self):
        # Recheck the actual floating-point operations used for drawing.
        width = drawing_number(self.page.width_mm)
        height = drawing_number(self.page.height_mm)
        line = self.stitch_line
        offset = drawing_number(line.offset_mm)
        if not line.thickness.is_hairline:
            drawing_number(line.thickness.value_mm)
        inner_width = width - 2 * offset
        if line.shape is SewingShape.SIDES:
            inner_height = height - 3
        else:
            inner_height = height - 2 * offset
        if min(inner_width, inner_height) <= 0:
            raise ValidationError("sewing geometry collapses at drawing precision")
        if 2 * drawing_number(line.radius_mm) > min(inner_width, inner_height):
            raise ValidationError("line radius exceeds drawing bounds")
        if (self.cut_line and
                2 * drawing_number(self.cut_line.radius_mm) > min(width, height)):
            raise ValidationError("cut radius exceeds drawing bounds")
        if self.holes:
            diameter = drawing_number(self.holes.diameter_mm)
            inset = drawing_number(self.holes.offset_mm)
            radius = diameter / 2
            if (width == height or radius == 0 or inset < radius
                    or max(width, height) - 2 * inset <= 0
                    or 2 * inset + diameter > max(width, height)):
                raise ValidationError("hole geometry collapses at drawing precision")
