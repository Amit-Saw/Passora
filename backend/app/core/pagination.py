"""Optional bounded pagination while preserving mandatory array responses."""

import math
from dataclasses import dataclass
from typing import Annotated

from fastapi import Query, Response

MAX_PAGE_SIZE = 100
DEFAULT_PAGE_SIZE = 20


@dataclass(frozen=True)
class Page:
    """One requested page with a validated size."""

    number: int
    size: int

    @property
    def offset(self) -> int:
        return (self.number - 1) * self.size


def page_from_values(page: int | None, page_size: int | None) -> Page | None:
    """Build a page from already validated values, if any were supplied."""
    if page is None and page_size is None:
        return None
    return Page(number=page or 1, size=page_size or DEFAULT_PAGE_SIZE)


def pagination_params(
    page: Annotated[int | None, Query(ge=1)] = None,
    page_size: Annotated[int | None, Query(ge=1, le=MAX_PAGE_SIZE)] = None,
) -> Page | None:
    """Return pagination only when explicitly requested; otherwise keep legacy lists."""
    return page_from_values(page, page_size)


def set_pagination_headers(response: Response, page: Page, total: int) -> None:
    """Expose metadata through headers so collection bodies remain arrays."""
    response.headers["X-Total-Count"] = str(total)
    response.headers["X-Page"] = str(page.number)
    response.headers["X-Page-Size"] = str(page.size)
    response.headers["X-Total-Pages"] = str(math.ceil(total / page.size))
