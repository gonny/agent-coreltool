from agent_coreltool.adapters.fake_document_creation import FakeDocumentCreation
from agent_coreltool.application.create_page import (
    CreatePageCommand,
    CreatePageUseCase,
)


def test_fake_records_request_and_has_no_save_operations():
    fake = FakeDocumentCreation()
    CreatePageUseCase(fake).execute(CreatePageCommand("30", "40"))
    assert len(fake.calls) == 1
    assert fake.save_calls == []
    assert fake.close_calls == []
    assert fake.delete_calls == []


def test_save_methods_are_blocked():
    fake = FakeDocumentCreation()
    for method in (fake.Save, fake.SaveAs, fake.SaveAsCopy):
        try:
            method("forbidden")
        except AssertionError:
            pass
        else:
            raise AssertionError("save operation was not blocked")


def test_close_and_delete_operations_are_blocked():
    fake = FakeDocumentCreation()
    for method in (fake.close, fake.delete):
        try:
            method("forbidden")
        except AssertionError:
            pass
        else:
            raise AssertionError("document mutation operation was not blocked")
