from decimal import Decimal
from typing import Optional, Union

from agent_coreltool.domain.page import (
    CutLine,
    CreatePageRequest,
    LineStyle,
    LineThickness,
    PageDimensions,
    StitchLine,
    Unit,
    ValidationError,
)
from agent_coreltool.ports.document_creation import (
    CreationOutcome,
    CreationState,
    DocumentCreationPort,
)


class CreatePageCommand:
    def __init__(self, width, height, width_unit=Unit.MM,
                 height_unit=Unit.MM, line_offset=Decimal("1.5"),
                 line_style=LineStyle.DASHED, line_thickness=None,
                 line_radius=Decimal("0"), cut_line=False,
                 cut_line_radius=Decimal("0")):
        self.width = width
        self.height = height
        self.width_unit = width_unit
        self.height_unit = height_unit
        self.line_offset = line_offset
        self.line_style = line_style
        self.line_thickness = line_thickness
        self.line_radius = line_radius
        self.cut_line = cut_line
        self.cut_line_radius = cut_line_radius
class CreatePageUseCase:
    def __init__(self, document_creation: DocumentCreationPort):
        self.document_creation = document_creation

    def execute(self, command: CreatePageCommand) -> CreationOutcome:
        try:
            page = PageDimensions(
                command.width, command.height,
                command.width_unit, command.height_unit,
            )
            thickness = LineThickness.hairline()
            if command.line_thickness is not None:
                thickness = LineThickness.of(command.line_thickness)
            line = StitchLine(
                page,
                offset_mm=command.line_offset,
                style=command.line_style,
                thickness=thickness,
                radius_mm=command.line_radius,
            )
            cut_line = None
            if command.cut_line:
                cut_line = CutLine(
                    page,
                    radius_mm=command.cut_line_radius,
                )
            request = CreatePageRequest(page, line, cut_line)
        except ValidationError as error:
            return CreationOutcome(
                CreationState.NOT_CREATED,
                f"Request rejected before document creation: {error}",
            )

        return self.document_creation.create_document(request)
