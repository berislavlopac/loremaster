"""Wrappers that add behaviour around any `ChatModel`.

A wrapper implements the `ChatModel` port and holds another `ChatModel`, passing each
call on to it (the Decorator pattern, at the level of objects). Wrappers work around
every provider's adapter, and stack; `wiring` decides which ones are applied, and in
what order.
"""

from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
import time

from pydantic import BaseModel

from loremaster.application.chat import ChatModel, ChatModelError, Message, Reply


class ModelCall(BaseModel):
    """One line of the model-call log: a request, and the reply it got."""

    at: datetime
    """When the call was made."""
    seconds: float
    """How long the model took to reply."""
    system: str
    messages: list[Message]
    reply: Reply | None = None
    """The reply, when the call succeeded."""
    error: str | None = None
    """What went wrong, when the call failed."""


class ChatModelLoggingWrapper:
    """Records every call to the model it wraps, in full, to the model-call log."""

    def __init__(self, inner: ChatModel, log_path: Path) -> None:
        """Wrap a model so that its calls are logged.

        Args:
            inner: The model that answers the calls.
            log_path: The JSON Lines file each call is appended to. The file and its
                directory are created on first use.
        """
        self._inner = inner
        self._log_path = log_path

    async def complete(self, system: str, messages: Sequence[Message]) -> Reply:
        """Pass the call to the wrapped model, and log it once it has finished.

        A failed call is logged with its error, which then propagates unchanged.
        """
        at = datetime.now(UTC)
        started = time.monotonic()
        try:
            reply = await self._inner.complete(system, messages)
        except ChatModelError as error:
            self._append(
                ModelCall(
                    at=at,
                    seconds=time.monotonic() - started,
                    system=system,
                    messages=list(messages),
                    error=str(error),
                )
            )
            raise
        self._append(
            ModelCall(
                at=at,
                seconds=time.monotonic() - started,
                system=system,
                messages=list(messages),
                reply=reply,
            )
        )
        return reply

    def _append(self, record: ModelCall) -> None:
        # Appending one line to a local file takes far less time than the model call
        # it records, so it is written directly rather than handed to a thread.
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        with self._log_path.open("a", encoding="utf-8") as log:
            log.write(record.model_dump_json() + "\n")
