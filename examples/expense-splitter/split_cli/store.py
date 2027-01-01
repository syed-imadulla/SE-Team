"""The data file: load, validate and save atomically. The only file I/O."""
import contextlib
import dataclasses
import json
import os
import stat
from collections.abc import Sequence

from .core import MAX_PAISE, Expense, duplicate_name, normalise_name

VERSION = 1


class DataError(Exception):
    """The data file cannot be used or saved."""


def load(path: str) -> list[Expense]:
    # stat("") says "not found", which would pass for an empty history.
    if not path:
        raise DataError("cannot read data file '': empty path")
    try:
        # Checked before opening, because opening a FIFO would block.
        if not stat.S_ISREG(os.stat(path).st_mode):
            raise DataError(f"cannot read data file '{path}': not a regular file")
        with open(path, encoding="utf-8") as stream:
            return _parse(stream.read())
    except FileNotFoundError:
        return []
    except OSError as error:
        raise DataError(f"cannot read data file '{path}': {error.strerror}") from error
    except (ValueError, RecursionError) as error:
        raise DataError(f"invalid data file '{path}': {error}") from error


def _parse(text: str) -> list[Expense]:
    document = json.loads(text, object_pairs_hook=_unique_keys)
    _check_keys(document, {"version", "expenses"})
    version = document["version"]
    # type() rather than isinstance(): true and 1.0 are not version 1.
    if type(version) is not int or version != VERSION:
        raise ValueError("unsupported version")
    if not isinstance(document["expenses"], list):
        raise ValueError("expenses is not a list")
    expenses = []
    for number, item in enumerate(document["expenses"], 1):
        try:
            expenses.append(_parse_expense(item))
        except ValueError as error:
            raise ValueError(f"expense {number}: {error}") from error
    return expenses


def _unique_keys(pairs):
    result = dict(pairs)
    # None fails the type check where it occurs, so the error can name the expense.
    return result if len(result) == len(pairs) else None


def _check_keys(value, keys):
    if not isinstance(value, dict) or value.keys() != keys:
        raise ValueError(f"expected an object with keys {', '.join(sorted(keys))}, each once")


def _parse_expense(item) -> Expense:
    _check_keys(item, {"payer", "amount_paise", "sharers"})
    payer, amount, sharers = item["payer"], item["amount_paise"], item["sharers"]
    if type(amount) is not int or not 0 < amount <= MAX_PAISE:
        raise ValueError("amount_paise out of range")
    if not isinstance(sharers, list) or not sharers:
        raise ValueError("sharers is not a non-empty list")
    for name in (payer, *sharers):
        if not isinstance(name, str) or normalise_name(name) != name:
            raise ValueError("name is not a normalised string")
    if duplicate_name(sharers) is not None:
        raise ValueError("repeated sharer")
    return Expense(payer, amount, tuple(sharers))


def save(path: str, expenses: Sequence[Expense]) -> None:
    """Replace the file so that it always holds the complete old or new content."""
    document = {"version": VERSION, "expenses": [dataclasses.asdict(e) for e in expenses]}
    content = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    try:
        mode = _existing_mode(path)
        # Replacing needs only a writable directory, so honour write protection here.
        if mode is not None and not mode & stat.S_IWUSR:
            raise DataError(f"cannot save data file '{path}': file is read-only")
        _replace(os.path.realpath(path), content, mode)
    except OSError as error:
        raise DataError(f"cannot save data file '{path}': {error.strerror}") from error


def _existing_mode(path: str) -> int | None:
    """Permissions of the file at path, or None if it may safely be created."""
    try:
        return stat.S_IMODE(os.stat(path).st_mode)
    except FileNotFoundError:
        # realpath resolves "missing/.." lexically, which could overwrite another file.
        parent = os.path.dirname(path) or "."
        if not path or not os.path.isdir(parent) or os.path.exists(os.path.realpath(path)):
            raise
        return None


def _replace(target: str, content: str, mode: int | None) -> None:
    temp = os.path.join(os.path.dirname(target), f".split_cli-{os.urandom(8).hex()}.tmp")
    # Never wider than 0600 until the old mode is applied; a new file follows the umask.
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666 if mode is None else 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            if mode is not None:
                os.fchmod(fd, mode)
            stream.write(content)
            stream.flush()
            os.fsync(fd)
        os.replace(temp, target)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(temp)
        raise
