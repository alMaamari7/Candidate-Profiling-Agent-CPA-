from sqlalchemy.orm import Session

from cpa.models.source import Source
from cpa.models.user import User
from cpa.repositories.source_repo import SourceRepository
from cpa.repositories.user_repo import UserRepository


def _make_user(email: str = "test@example.com") -> User:
    """Helper: build a User instance (not persisted)."""
    return User(
        email=email,
        first_name="Test",
        last_name="User",
        hashed_password="not-a-real-hash",
    )

def _make_source(user: User, content_hash: str = "a" * 64) -> Source:
    """Helper: build a Source instance (not persisted)."""
    return Source(
        user_id=user.id,
        name="Lebenslauf",
        kind="pdf",
        location="data/sources/1/cv.pdf",
        content_hash=content_hash,
    )

def test_get_all_sources_by_user_id(db_session: Session) -> None:
    """get_all_sources_by_user_id returns all sources for a user."""
    # ----------Arrange----------
    repo_user = UserRepository(db_session)
    repo_source = SourceRepository(db_session)  
    user = _make_user(email="test@example.com")
    repo_user.add(user)
    source1 = _make_source(user, content_hash="a" * 64)
    source2 = _make_source(user, content_hash="b" * 64)
    repo_source.add(source1)
    repo_source.add(source2)
    db_session.commit()
    #---------Act----------
    all_sources = repo_source.get_all_sources_by_user_id(user.id)

    #---------Assert----------
    assert len(all_sources) == 2


def test_find_by_hash_returns_correct_source(db_session: Session) -> None:
    """find_by_hash returns the correct source for a user and hash."""
    user_repo = UserRepository(db_session)
    source_repo = SourceRepository(db_session)
    user = _make_user(email="test@example.com")
    user_repo.add(user)
    source = _make_source(user, content_hash="a" * 64)
    source_repo.add(source)
    db_session.commit()
    #---------Act----------
    found_source = source_repo.find_by_hash(user.id, source.content_hash)

    #---------Assert----------
    assert found_source is not None


def test_find_by_hash_returns_none_for_missing(db_session: Session) -> None:
    """find_by_hash returns None when no matching source exists."""
    user_repo = UserRepository(db_session)
    source_repo = SourceRepository(db_session)
    user = _make_user(email="test@example.com")
    user_repo.add(user)
    db_session.commit()
    #---------Act----------
    found_source = source_repo.find_by_hash(user.id, "non-existent-hash")

    #---------Assert----------
    assert found_source is None 


def test_returns_only_users_sources(db_session: Session) -> None:
    """get_all_sources_by_user_id returns only sources for the specified user."""
    user_repo = UserRepository(db_session)
    source_repo = SourceRepository(db_session)
    user1= _make_user(email="test1@example.com")
    user2 = _make_user(email="test2@example.com")
    user_repo.add(user1)
    user_repo.add(user2)
    source1 = _make_source(user1, content_hash="a" * 64)
    source2 = _make_source(user2, content_hash="b" * 64)
    source_repo.add(source1)
    source_repo.add(source2)
    db_session.commit()
    #---------Act----------
    sources = source_repo.get_all_sources_by_user_id(user1.id)
    #---------Assert----------
    assert len(sources) == 1
    assert sources[0] == source1



def test_list_by_user_id_returns_empty_list_for_no_sources(db_session: Session) -> None:
    """get_all_sources_by_user_id returns an empty list when user has no sources."""
    user_repo = UserRepository(db_session)
    source_repo = SourceRepository(db_session)
    user = _make_user(email="test@example.com")
    user_repo.add(user)
    db_session.commit()
    #---------Act----------
    sources = source_repo.get_all_sources_by_user_id(user.id)
    #---------Assert----------
    assert len(sources) == 0   


