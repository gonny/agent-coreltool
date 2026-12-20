from typing import Optional

from agent_coreltool.domain.page import LineStyle
from agent_coreltool.ports.document_creation import (
    CreationOutcome,
    CreationState,
)


DEFAULT_CORELDRAW_PROGID = "CorelDRAW.Application"
CDR_MILLIMETER = 3
POINTS_PER_MILLIMETER = 72.0 / 25.4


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

            line = request.stitch_line
            offset_mm = float(line.offset_mm)
            line_width_mm = width_mm - 2.0 * offset_mm
            line_height_mm = height_mm - 2.0 * offset_mm
            radius_mm = float(line.radius_mm)

            layer = getattr(page, "ActiveLayer", None)
            if layer is None:
                layer = document.ActiveLayer

            shape = layer.CreateRectangle2(
                offset_mm,
                offset_mm,
                line_width_mm,
                line_height_mm,
                radius_mm,
                radius_mm,
                radius_mm,
                radius_mm,
            )

            outline = shape.Outline
            if line.thickness.is_hairline:
                outline.Width = 0.0
            else:
                outline.Width = float(line.thickness.value_mm) * POINTS_PER_MILLIMETER

            if line.style is LineStyle.DASHED:
                outline.Style = application.CreateOutlineStyle(
                    2,
                    1.0,
                    1.0,
                )
            else:
                outline.Style = application.CreateOutlineStyle(1, 1.0)

            fill = getattr(shape, "Fill", None)
            if fill is not None:
                apply_no_fill = getattr(fill, "ApplyNoFill", None)
                if apply_no_fill is not None:
                    apply_no_fill()
        except Exception:
            document_id = self._document_id(document)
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

        document_id = self._document_id(document)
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
    def _document_id(document) -> Optional[str]:
        try:
            name = document.Name
        except Exception:
            return None
        if isinstance(name, str) and name.strip():
            return name.strip()
        return None
