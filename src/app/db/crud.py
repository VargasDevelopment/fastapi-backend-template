from collections.abc import Mapping
from typing import Any
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session, SQLModel, delete, func, select


class Page[T](BaseModel):
    items: list[T]
    total: int
    limit: int
    offset: int


def create[ModelT: SQLModel](
    session: Session, model: type[ModelT], data: Mapping[str, Any]
) -> ModelT:
    instance = model(**dict(data))
    session.add(instance)
    _commit_and_refresh(session, instance)
    return instance


def get[ModelT: SQLModel](
    session: Session, model: type[ModelT], record_id: UUID | str | int
) -> ModelT | None:
    return session.get(model, record_id)


def get_by[ModelT: SQLModel](
    session: Session, model: type[ModelT], **filters: Any
) -> ModelT | None:
    return session.exec(select(model).where(*_conditions(model, filters))).first()


def list_all[ModelT: SQLModel](
    session: Session,
    model: type[ModelT],
    *,
    limit: int = 100,
    offset: int = 0,
    **filters: Any,
) -> list[ModelT]:
    statement = select(model).where(*_conditions(model, filters)).offset(offset).limit(limit)
    return list(session.exec(statement).all())


def paginate[ModelT: SQLModel](
    session: Session,
    model: type[ModelT],
    *,
    limit: int = 100,
    offset: int = 0,
    **filters: Any,
) -> Page[ModelT]:
    conditions = _conditions(model, filters)
    total = session.exec(select(func.count()).select_from(model).where(*conditions)).one()
    items = list(session.exec(select(model).where(*conditions).offset(offset).limit(limit)).all())
    return Page(items=items, total=total, limit=limit, offset=offset)


def update[ModelT: SQLModel](
    session: Session,
    instance: ModelT,
    data: Mapping[str, Any] | BaseModel,
    *,
    exclude_unset: bool = True,
) -> ModelT:
    values = _values(data, exclude_unset=exclude_unset)
    for key, value in values.items():
        if not hasattr(instance, key):
            raise ValueError(f"{type(instance).__name__} has no field {key!r}")
        setattr(instance, key, value)

    session.add(instance)
    _commit_and_refresh(session, instance)
    return instance


def delete_by_id[ModelT: SQLModel](
    session: Session, model: type[ModelT], record_id: UUID | str | int
) -> bool:
    instance = get(session, model, record_id)
    if instance is None:
        return False

    session.delete(instance)
    session.commit()
    return True


def delete_where[ModelT: SQLModel](session: Session, model: type[ModelT], **filters: Any) -> int:
    result = session.exec(delete(model).where(*_conditions(model, filters)))
    session.commit()
    return result.rowcount or 0


def exists[ModelT: SQLModel](session: Session, model: type[ModelT], **filters: Any) -> bool:
    return get_by(session, model, **filters) is not None


def _commit_and_refresh[ModelT: SQLModel](session: Session, instance: ModelT) -> None:
    try:
        session.commit()
        session.refresh(instance)
    except SQLAlchemyError:
        session.rollback()
        raise


def _conditions[ModelT: SQLModel](model: type[ModelT], filters: Mapping[str, Any]) -> list[Any]:
    missing = [name for name in filters if not hasattr(model, name)]
    if missing:
        joined = ", ".join(sorted(missing))
        raise ValueError(f"{model.__name__} has no field(s): {joined}")
    return [getattr(model, name) == value for name, value in filters.items()]


def _values(data: Mapping[str, Any] | BaseModel, *, exclude_unset: bool) -> dict[str, Any]:
    if isinstance(data, BaseModel):
        return data.model_dump(exclude_unset=exclude_unset)
    return dict(data)
