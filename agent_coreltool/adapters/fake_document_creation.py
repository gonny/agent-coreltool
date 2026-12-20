from agent_coreltool.application.create_page import (
    CreationOutcome,
    CreationState,
)


class FakeDocumentCreation:
    def __init__(self, mode="success", document_id="fake-document-1"):
        self.mode = mode
        self.document_id = document_id
        self.calls = []
        self.save_calls = []
        self.close_calls = []
        self.delete_calls = []

    def create_document(self, request):
        self.calls.append(request)
        if self.mode == "success":
            return CreationOutcome(
                CreationState.SUCCESS,
                "Document created",
                self.document_id,
            )
        if self.mode == "not_created":
            return CreationOutcome(
                CreationState.NOT_CREATED,
                "Document creation was confirmed not to have occurred",
            )
        if self.mode == "partial":
            return CreationOutcome(
                CreationState.PARTIAL,
                "An identifiable partial document remains open for operator review",
                self.document_id,
            )
        if self.mode == "unknown":
            return CreationOutcome(
                CreationState.UNKNOWN,
                "The result is unknown; inspect open documents",
            )
        raise ValueError("unsupported fake adapter mode")

    def Save(self, *args, **kwargs):
        self.save_calls.append(("Save", args, kwargs))
        raise AssertionError("the first slice must not save")

    def SaveAs(self, *args, **kwargs):
        self.save_calls.append(("SaveAs", args, kwargs))
        raise AssertionError("the first slice must not save")

    def SaveAsCopy(self, *args, **kwargs):
        self.save_calls.append(("SaveAsCopy", args, kwargs))
        raise AssertionError("the first slice must not save")

    def close(self, *args, **kwargs):
        self.close_calls.append(("close", args, kwargs))
        raise AssertionError("the first slice must not close documents")

    def delete(self, *args, **kwargs):
        self.delete_calls.append(("delete", args, kwargs))
        raise AssertionError("the first slice must not delete documents")
