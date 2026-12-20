from typing import Protocol

from agent_coreltool.domain.page import CreatePageRequest


class DocumentCreationPort(Protocol):
    def create_document(self, request: CreatePageRequest):
        """Create a new unsaved document and return a creation outcome."""
