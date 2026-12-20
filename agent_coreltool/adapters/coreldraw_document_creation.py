from typing import Optional

from agent_coreltool.domain.page import LineStyle, SewingShape
from agent_coreltool.ports.document_creation import (
    CreationOutcome,
    CreationState,
)


DEFAULT_CORELDRAW_PROGID = "CorelDRAW.Application"
CDR_MILLIMETER = 3
CDR_HAIRLINE = 0.0762


class CorelDrawDocumentCreation:
    def __init__(
        self,
        com_client=None,
        progid: str = DEFAULT_CORELDRAW_PROGID,
        visible: Optional[bool] = None,
    ):
        self.com_client = com_client
        self.progid = progid
        self.visible = visible

    def create_document(self, request):
        try:
            com_client = self.com_client
            if com_client is None:
                import win32com.client as com_client

            application = com_client.Dispatch(self.progid)
            if self.visible is not None:
                application.Visible = self.visible
        except Exception:
            return CreationOutcome(
                CreationState.NOT_CREATED,
                "CorelDRAW COM application could not be connected; no document creation was attempted.",
            )

        try:
            before_document_names = self._document_names(application)
            document = application.CreateDocument()
        except Exception:
            return CreationOutcome(
                CreationState.UNKNOWN,
                "The CorelDRAW document creation call failed; creation result is unknown.",
            )

        try:
            document.Unit = CDR_MILLIMETER

            page = document.ActivePage
            width_mm = float(request.page.width_mm)
            height_mm = float(request.page.height_mm)
            if hasattr(page, "SetSize"):
                page.SetSize(width_mm, height_mm)
            else:
                page.SizeWidth = width_mm
                page.SizeHeight = height_mm

            page_x, page_y, _, _ = page.GetBoundingBox(0.0, 0.0, 0.0, 0.0)
            line = request.stitch_line
            offset_mm = float(line.offset_mm)
            line_width_mm = width_mm - 2.0 * offset_mm
            line_height_mm = height_mm - 2.0 * offset_mm
            radius_mm = float(line.radius_mm)

            layer = getattr(page, "ActiveLayer", None)
            if layer is None:
                layer = document.ActiveLayer

            if line.shape is SewingShape.SIDES:
                left_x = page_x + offset_mm
                right_x = page_x + width_mm - offset_mm
                line_y = page_y + 1.5
                line_height = height_mm - 3.0
                for name, x in (
                    ("SEWING_LINE_LEFT", left_x),
                    ("SEWING_LINE_RIGHT", right_x),
                ):
                    shape = layer.CreateLineSegment(
                        x, line_y, x, line_y + line_height
                    )
                    self._configure_sewing_outline(
                        application, shape, line
                    )
                    shape.Name = name
            else:
                shape = layer.CreateRectangle2(
                    page_x + offset_mm,
                    page_y + offset_mm,
                    line_width_mm,
                    line_height_mm,
                    radius_mm,
                    radius_mm,
                    radius_mm,
                    radius_mm,
                )
                self._configure_sewing_outline(
                    application, shape, line
                )
                shape.Name = "SEWING_LINE"

            self._create_manual_dimensions(
                application,
                layer,
                page_x,
                page_y,
                width_mm,
                height_mm,
            )

            if request.center_line is not None:
                center_shape = layer.CreateLineSegment(
                    page_x,
                    page_y + height_mm / 2.0,
                    page_x + width_mm,
                    page_y + height_mm / 2.0,
                )
                self._configure_black_hairline(
                    application,
                    center_shape,
                    dashed=True,
                )
                center_shape.Name = "CENTER_LINE"

            if request.holes is not None:
                diameter_mm = float(request.holes.diameter_mm)
                hole_offset_mm = float(request.holes.offset_mm)
                if width_mm < height_mm:
                    hole_positions = (
                        (page_x + hole_offset_mm - diameter_mm / 2.0,
                         page_y + height_mm / 2.0 - diameter_mm / 2.0,
                         "HOLE_LEFT"),
                        (page_x + width_mm - hole_offset_mm - diameter_mm / 2.0,
                         page_y + height_mm / 2.0 - diameter_mm / 2.0,
                         "HOLE_RIGHT"),
                    )
                else:
                    hole_positions = (
                        (page_x + width_mm / 2.0 - diameter_mm / 2.0,
                         page_y + hole_offset_mm - diameter_mm / 2.0,
                         "HOLE_BOTTOM"),
                        (page_x + width_mm / 2.0 - diameter_mm / 2.0,
                         page_y + height_mm - hole_offset_mm - diameter_mm / 2.0,
                         "HOLE_TOP"),
                    )
                for hole_x, hole_y, hole_name in hole_positions:
                    hole_shape = layer.CreateEllipse2(
                        hole_x,
                        hole_y,
                        diameter_mm,
                        diameter_mm,
                    )
                    self._configure_black_hairline(
                        application,
                        hole_shape,
                        dashed=False,
                    )
                    hole_fill = getattr(hole_shape, "Fill", None)
                    if hole_fill is None:
                        raise AttributeError("hole shape exposes no Fill interface")
                    apply_no_fill = getattr(hole_fill, "ApplyNoFill", None)
                    if apply_no_fill is None:
                        raise AttributeError(
                            "hole Fill interface exposes no ApplyNoFill")
                    apply_no_fill()
                    hole_shape.Name = hole_name

            cut_line = request.cut_line
            if cut_line is not None:
                cut_radius_mm = float(cut_line.radius_mm)
                cut_shape = layer.CreateRectangle2(
                    page_x,
                    page_y,
                    width_mm,
                    height_mm,
                    cut_radius_mm,
                    cut_radius_mm,
                    cut_radius_mm,
                    cut_radius_mm,
                )
                cut_outline = cut_shape.Outline
                cut_outline.Style = application.CreateOutlineStyle(1, 1.0)
                cut_outline.Width = CDR_HAIRLINE
                cut_outline.Color.RGBAssign(255, 0, 0)
                cut_fill = getattr(cut_shape, "Fill", None)
                if cut_fill is None:
                    raise AttributeError("cut line exposes no Fill interface")
                apply_no_fill = getattr(cut_fill, "ApplyNoFill", None)
                if apply_no_fill is None:
                    raise AttributeError(
                        "cut line Fill interface exposes no ApplyNoFill")
                apply_no_fill()
                cut_shape.Name = "CUT_LINE"
        except Exception:
            document_id = self._document_id(
                application,
                document,
                before_document_names,
            )
            if document_id is not None:
                message = (
                    "A partial CorelDRAW document was left open for operator review "
                    f"(document identity: {document_id})."
                )
            else:
                message = (
                    "A partial CorelDRAW document may remain open, but its identity "
                    "could not be confirmed; inspect open documents."
                )
            return CreationOutcome(
                CreationState.PARTIAL,
                message,
                document_id,
            )

        document_id = self._document_id(
            application,
            document,
            before_document_names,
        )
        if document_id is None:
            message = (
                "CorelDRAW document created and configured, but document identity "
                "could not be confirmed."
            )
        else:
            message = f"CorelDRAW document created: {document_id}"
        return CreationOutcome(
            CreationState.SUCCESS,
            message,
            document_id,
        )

    def _configure_sewing_outline(self, application, shape, line):
        outline = shape.Outline
        if line.style is LineStyle.DASHED:
            outline.Style = application.CreateOutlineStyle(2, 11.0, 11.0)
        else:
            outline.Style = application.CreateOutlineStyle(1, 1.0)
        if line.thickness.is_hairline:
            outline.Width = CDR_HAIRLINE
        else:
            outline.Width = float(line.thickness.value_mm)
        outline.Color.RGBAssign(0, 0, 0)
        outline.LineJoin = 0
        outline.MiterLimit = 5.0
        outline.LineCaps = 0
        outline.Justification = -1

        fill = getattr(shape, "Fill", None)
        if fill is None:
            raise AttributeError("shape exposes no Fill interface")
        apply_no_fill = getattr(fill, "ApplyNoFill", None)
        if apply_no_fill is None:
            raise AttributeError("shape Fill interface exposes no ApplyNoFill")
        apply_no_fill()

    def _configure_black_hairline(
        self, application, shape, dashed=False
    ):
        outline = shape.Outline
        if dashed:
            outline.Style = application.CreateOutlineStyle(2, 11.0, 11.0)
        else:
            outline.Style = application.CreateOutlineStyle(1, 1.0)
        outline.Width = CDR_HAIRLINE
        outline.Color.RGBAssign(0, 0, 0)

    def _create_manual_dimensions(
        self,
        application,
        layer,
        page_x,
        page_y,
        width_mm,
        height_mm,
    ):
        width_line_y = page_y - 5.0
        height_line_x = page_x - 5.0

        width_dimension = layer.CreateLineSegment(
            page_x,
            width_line_y,
            page_x + width_mm,
            width_line_y,
        )
        width_extension_left = layer.CreateLineSegment(
            page_x,
            page_y,
            page_x,
            width_line_y,
        )
        width_extension_right = layer.CreateLineSegment(
            page_x + width_mm,
            page_y,
            page_x + width_mm,
            width_line_y,
        )
        height_dimension = layer.CreateLineSegment(
            height_line_x,
            page_y,
            height_line_x,
            page_y + height_mm,
        )
        height_extension_bottom = layer.CreateLineSegment(
            page_x,
            page_y,
            height_line_x,
            page_y,
        )
        height_extension_top = layer.CreateLineSegment(
            page_x,
            page_y + height_mm,
            height_line_x,
            page_y + height_mm,
        )
        width_tick_left = layer.CreateLineSegment(
            page_x,
            width_line_y - 1.0,
            page_x,
            width_line_y + 1.0,
        )
        width_tick_right = layer.CreateLineSegment(
            page_x + width_mm,
            width_line_y - 1.0,
            page_x + width_mm,
            width_line_y + 1.0,
        )
        height_tick_bottom = layer.CreateLineSegment(
            height_line_x - 1.0,
            page_y,
            height_line_x + 1.0,
            page_y,
        )
        height_tick_top = layer.CreateLineSegment(
            height_line_x - 1.0,
            page_y + height_mm,
            height_line_x + 1.0,
            page_y + height_mm,
        )

        dimension_shapes = (
            width_dimension,
            width_extension_left,
            width_extension_right,
            height_dimension,
            height_extension_bottom,
            height_extension_top,
            width_tick_left,
            width_tick_right,
            height_tick_bottom,
            height_tick_top,
        )
        dimension_names = (
            "DIMENSION_WIDTH_LINE",
            "DIMENSION_WIDTH_LINE",
            "DIMENSION_WIDTH_LINE",
            "DIMENSION_HEIGHT_LINE",
            "DIMENSION_HEIGHT_LINE",
            "DIMENSION_HEIGHT_LINE",
            "DIMENSION_WIDTH_LINE",
            "DIMENSION_WIDTH_LINE",
            "DIMENSION_HEIGHT_LINE",
            "DIMENSION_HEIGHT_LINE",
        )
        for dimension_shape, dimension_name in zip(
            dimension_shapes,
            dimension_names,
        ):
            self._configure_black_hairline(
                application,
                dimension_shape,
                dashed=False,
            )
            dimension_shape.Name = dimension_name

        width_text = layer.CreateArtisticText(
            page_x + width_mm / 2.0,
            width_line_y - 2.0,
            f"{width_mm:.2f}".replace(".", ",") + " mm",
        )
        height_text = layer.CreateArtisticText(
            height_line_x - 2.0,
            page_y + height_mm / 2.0,
            f"{height_mm:.2f}".replace(".", ",") + " mm",
        )
        for text_shape, name in (
            (width_text, "DIMENSION_WIDTH"),
            (height_text, "DIMENSION_HEIGHT"),
        ):
            text_shape.Name = name
            font_properties = text_shape.Text.FontProperties
            font_properties.Size = 6

    @staticmethod
    def _document_names(application) -> Optional[set]:
        try:
            documents = application.Documents
            count = int(documents.Count)
            names = set()
            for index in range(1, count + 1):
                name = documents.Item(index).Name
                if isinstance(name, str) and name.strip():
                    names.add(name.strip())
            return names
        except Exception:
            return None

    @staticmethod
    def _document_id(application, document, before_names) -> Optional[str]:
        try:
            name = document.Name
        except Exception:
            return None
        if not isinstance(name, str) or not name.strip():
            return None
        name = name.strip()
        if before_names is not None and name in before_names:
            return None

        try:
            documents = application.Documents
            count = int(documents.Count)
            matching = 0
            for index in range(1, count + 1):
                candidate = documents.Item(index).Name
                if isinstance(candidate, str) and candidate.strip() == name:
                    matching += 1
            if matching == 1:
                return name
        except Exception:
            return None
        return None
