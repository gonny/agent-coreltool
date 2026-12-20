from decimal import Decimal, InvalidOperation
from enum import Enum
from fractions import Fraction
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


def exact_fraction(value: Decimal) -> Fraction:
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
    def __init__(self, page: PageDimensions, offset_mm: Number = Decimal("1.5"),
                 style: Union[LineStyle, str] = LineStyle.DASHED,
                 thickness: LineThickness = None,
                 radius_mm: Number = Decimal("0")):
        offset = finite_decimal(offset_mm, "line offset")
        if offset < 0:
            raise ValidationError("line offset must be greater than or equal to zero")
        if twice(offset) >= min(exact_fraction(page.width_mm), exact_fraction(page.height_mm)):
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
        line_width = exact_fraction(page.width_mm) - twice(offset)
        line_height = exact_fraction(page.height_mm) - twice(offset)
        if exact_fraction(radius) * 2 > min(line_width, line_height):
            raise ValidationError("line radius exceeds half of the shorter line side")

        self.offset_mm = offset
        self.style = parsed_style
        self.thickness = parsed_thickness
        self.radius_mm = radius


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


class CreatePageRequest:
    def __init__(self, page: PageDimensions, stitch_line: StitchLine,
                 cut_line: CutLine = None):
        self.page = page
        self.stitch_line = stitch_line
        self.cut_line = cut_line
