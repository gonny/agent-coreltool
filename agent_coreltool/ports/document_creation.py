from typing import Protocol
from enum import Enum
from typing import Optional

from agent_coreltool.domain.page import CreatePageRequest


class CreationState(str, Enum):
    SUCCESS = "success"
    NOT_CREATED = "not_created"
    PARTIAL = "partial"
    UNKNOWN = "unknown"


class CreationOutcome:
    def __init__(self, state: CreationState, message: str,
                 document_id: Optional[str] = None):
        self.state = state
        self.message = message
        self.document_id = document_id


class DocumentCreationPort(Protocol):
    def create_document(self, request: CreatePageRequest) -> CreationOutcome:
        """Create a new unsaved document and return a creation outcome."""
