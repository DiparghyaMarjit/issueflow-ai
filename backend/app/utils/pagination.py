"""Pagination helpers."""

from typing import TypeVar

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import PaginatedResponse

T = TypeVar("T")


async def paginate(
    session: AsyncSession,
    stmt: Select[tuple[T]],
    offset: int = 0,
    limit: int = 50,
) -> tuple[list[T], int]:
    limit = min(max(limit, 1), 100)
    offset = max(offset, 0)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = await session.scalar(count_stmt) or 0

    results = await session.scalars(stmt.offset(offset).limit(limit))
    return list(results.all()), total


def build_paginated_response(
    items: list[T],
    total: int,
    offset: int,
    limit: int,
) -> PaginatedResponse[T]:
    return PaginatedResponse(items=items, total=total, offset=offset, limit=limit)
