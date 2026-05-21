from uuid import uuid4

import pytest
from sqlmodel import Session, SQLModel, create_engine

from app.db import crud
from app.models import User


@pytest.fixture()
def session() -> Session:
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False})
    SQLModel.metadata.create_all(engine)
    with Session(engine) as db:
        yield db


def test_create_get_update_and_delete_user(session):
    user = crud.create(session, User, {"email": "user@example.com", "name": "User"})

    assert user.id is not None
    assert crud.get(session, User, user.id).email == "user@example.com"
    assert crud.get_by(session, User, email="user@example.com").id == user.id
    assert crud.exists(session, User, email="user@example.com") is True

    updated = crud.update(session, user, {"name": "Updated"})

    assert updated.name == "Updated"
    assert crud.delete_by_id(session, User, user.id) is True
    assert crud.get(session, User, user.id) is None


def test_list_all_and_paginate(session):
    crud.create(session, User, {"email": "a@example.com"})
    crud.create(session, User, {"email": "b@example.com"})
    crud.create(session, User, {"email": "c@example.com"})

    users = crud.list_all(session, User, limit=2)
    page = crud.paginate(session, User, limit=2, offset=1)

    assert len(users) == 2
    assert page.total == 3
    assert len(page.items) == 2
    assert page.limit == 2
    assert page.offset == 1


def test_invalid_filter_raises_value_error(session):
    with pytest.raises(ValueError, match="has no field"):
        crud.get_by(session, User, missing_field="nope")


def test_delete_by_id_returns_false_when_missing(session):
    assert crud.delete_by_id(session, User, uuid4()) is False
