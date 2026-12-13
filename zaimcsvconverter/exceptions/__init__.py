# Copyright (c) 2018 Yukihiko Shinoda
"""This module implements exceptions for this package."""

from __future__ import annotations

from typing import TYPE_CHECKING
from typing import TypeVar
from typing import cast
from typing import overload

from errorcollector import build_group

from zaimcsvconverter.errorhandling.error_handler import UndefinedContentErrorHandler

if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import Self

TypeVarDerivedError = TypeVar("TypeVarDerivedError", bound=Exception)
TypeVarDerivedBaseError = TypeVar("TypeVarDerivedBaseError", bound=BaseException)


class Error(Exception):
    """Base class for exceptions in this module.

    @see https://docs.python.org/3/tutorial/errors.html#user-defined-exceptions
    """


class LogicError(Error):
    """This Error indicates programing miss."""


# Reason: Intentionally named.
class SkipRecord(Error):  # noqa: N818
    """Target row is invalid."""


class InvalidCellError(Error):
    """Cell is invalid."""


class UndefinedContentError(InvalidCellError):
    """Store or item is undefined."""


class InvalidRecordError(Error, ExceptionGroup[InvalidCellError]):
    """Record is invalid.

    ExceptionGroup requires a subclass with extra data to override __new__ and derive(), so that split() and subgroup()
    keep the extra data.
    """

    undefined_content_error_handler: UndefinedContentErrorHandler

    def __new__(
        cls,
        message: str,
        exceptions: Sequence[InvalidCellError],
        undefined_content_error_handler: UndefinedContentErrorHandler,
    ) -> Self:
        instance = super().__new__(cls, message, exceptions)
        instance.undefined_content_error_handler = undefined_content_error_handler
        return instance

    @overload
    def derive(self, excs: Sequence[TypeVarDerivedError], /) -> ExceptionGroup[TypeVarDerivedError]: ...

    @overload
    def derive(self, excs: Sequence[TypeVarDerivedBaseError], /) -> BaseExceptionGroup[TypeVarDerivedBaseError]: ...

    def derive(self, excs: Sequence[BaseException], /) -> BaseExceptionGroup[BaseException]:
        # Reason: split() and subgroup() pass only sub-exceptions of this group, which are always InvalidCellError.
        return InvalidRecordError(
            self.message,
            cast("Sequence[InvalidCellError]", excs),
            self.undefined_content_error_handler,
        )

    @property
    def list_error(self) -> list[InvalidCellError]:
        """Return invalid cell errors in this record.

        This group never nests another group, so every sub-exception is an InvalidCellError.
        """
        return [error for error in self.exceptions if isinstance(error, InvalidCellError)]


class InvalidRecordErrorFactory:
    """Factory class for creating InvalidRecordError instances."""

    @staticmethod
    def create(
        list_error: list[InvalidCellError],
        *,
        undefined_content_error_handler: UndefinedContentErrorHandler | None = None,
    ) -> InvalidRecordError:
        """Create an InvalidRecordError from the invalid cell errors of a record.

        Args:
            list_error: List of cell errors, must not be empty
            undefined_content_error_handler: Handler for undefined content errors

        Returns:
            InvalidRecordError instance which groups the cell errors
        """
        handler = undefined_content_error_handler or UndefinedContentErrorHandler()
        error = build_group(
            "Invalid record",
            list_error,
            lambda message, errors: InvalidRecordError(message, errors, handler),
        )
        if error is None:
            msg = "Invalid record must have at least one invalid cell error."
            raise LogicError(msg)
        return error


class SomeInvalidInputCsvError(Error):
    pass
