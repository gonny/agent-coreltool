from typing import Optional

from agent_coreltool.domain.page import LineStyle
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

            outline = shape.Outline
            if line.style is LineStyle.DASHED:
                outline.Style = application.CreateOutlineStyle(
                    2,
                    1.0,
                    1.0,
                )
            else:
                outline.Style = application.CreateOutlineStyle(1, 1.0)

            if line.thickness.is_hairline:
                outline.Width = CDR_HAIRLINE
            else:
                outline.Width = float(line.thickness.value_mm)

            fill = getattr(shape, "Fill", None)
            if fill is not None:
                apply_no_fill = getattr(fill, "ApplyNoFill", None)
                if apply_no_fill is not None:
                    apply_no_fill()
            try:
                shape.Name = "SEWING_LINE"
            except Exception:
                pass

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
                try:
                    cut_outline.Color.RGBAssign(255, 0, 0)
                except Exception:
                    pass
                cut_fill = getattr(cut_shape, "Fill", None)
                if cut_fill is not None:
                    apply_no_fill = getattr(cut_fill, "ApplyNoFill", None)
                    if apply_no_fill is not None:
                        apply_no_fill()
                try:
                    cut_shape.Name = "CUT_LINE"
                except Exception:
                    pass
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
