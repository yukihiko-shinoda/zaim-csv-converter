# Copyright (c) 2026 Yukihiko Shinoda
"""Tests for exceptions/__init__.py."""

import pytest

from zaimcsvconverter.errorhandling.error_handler import UndefinedContentErrorHandler
from zaimcsvconverter.exceptions import InvalidCellError
from zaimcsvconverter.exceptions import InvalidRecordError
from zaimcsvconverter.exceptions import InvalidRecordErrorFactory
from zaimcsvconverter.exceptions import LogicError
from zaimcsvconverter.exceptions import UndefinedContentError


class TestInvalidRecordError:
    """Tests for InvalidRecordError."""

    def test_split_keeps_extra_data(self) -> None:
        """Split() should keep the undefined content error handler in both of the derived groups."""
        handler = UndefinedContentErrorHandler()
        undefined_content_error = UndefinedContentError("Store is undefined.")
        invalid_cell_error = InvalidCellError("Price is required.")
        error = InvalidRecordError("Invalid record", [undefined_content_error, invalid_cell_error], handler)
        match, rest = error.split(UndefinedContentError)
        assert isinstance(match, InvalidRecordError)
        assert isinstance(rest, InvalidRecordError)
        assert match.list_error == [undefined_content_error]
        assert rest.list_error == [invalid_cell_error]
        assert match.undefined_content_error_handler is handler
        assert rest.undefined_content_error_handler is handler

    def test_except_star(self) -> None:
        """Except* should catch the invalid cell errors in the record."""
        invalid_cell_error = InvalidCellError("Price is required.")
        caught: list[InvalidCellError] = []
        try:
            raise InvalidRecordErrorFactory.create([invalid_cell_error])
        except* InvalidCellError as group:
            caught.extend(error for error in group.exceptions if isinstance(error, InvalidCellError))
        assert caught == [invalid_cell_error]


class TestInvalidRecordErrorFactory:
    """Tests for InvalidRecordErrorFactory."""

    def test_create(self) -> None:
        """Create() should group the invalid cell errors with a default undefined content error handler."""
        list_error = [InvalidCellError("Price is required.")]
        error = InvalidRecordErrorFactory.create(list_error)
        assert error.list_error == list_error
        assert not error.undefined_content_error_handler.is_presented

    def test_create_empty(self) -> None:
        """Create() should raise LogicError since a record without invalid cell error isn't invalid."""
        with pytest.raises(LogicError):
            InvalidRecordErrorFactory.create([])
