from collections import Counter

import pytest
from pydantic import ValidationError

from app.contract import OPERATIONS
from app.schemas import MusicaAtualizar, PlaylistAtualizar, PlaylistCriar, UsuarioAtualizar, UsuarioCriar
from protos import music_service_pb2
from scripts.seed import SIZES, signature, synthetic_rows


def test_contract_surface():
    assert len({operation.name for operation in OPERATIONS}) == 18
    assert Counter(operation.method for operation in OPERATIONS) == {
        "GET": 9, "POST": 3, "PUT": 3, "DELETE": 3,
    }
    assert [method.name for method in music_service_pb2.DESCRIPTOR.services_by_name["MusicService"].methods] == [
        operation.rpc for operation in OPERATIONS
    ]


def test_normalize_email_and_false():
    user = UsuarioCriar(nome=" Ana ", idade=0, email=" ANA@EXAMPLE.COM ", ativo=False)
    assert user.model_dump() == dict(nome="Ana", idade=0, email="ana@example.com", ativo=False)


def test_distinguish_optional_values():
    assert UsuarioAtualizar(ativo=False).model_dump(exclude_unset=True) == {"ativo": False}
    assert MusicaAtualizar(album=None).model_dump(exclude_unset=True) == {"album": None}


@pytest.mark.parametrize("value", [[], [1, 1], [0], [True], [2**63], None])
def test_validate_playlist_items(value):
    with pytest.raises(ValidationError):
        PlaylistCriar(nome="Teste", publica=True, usuario_id=1, musica_ids=value)


@pytest.mark.parametrize("data", [{}, {"publica": None}, {"usuario_id": 1}, {"musica_ids": []}])
def test_validate_playlist_updates(data):
    with pytest.raises(ValidationError):
        PlaylistAtualizar.model_validate(data)


@pytest.mark.parametrize("profile", SIZES)
def test_seed_deterministic(profile):
    rows = synthetic_rows(profile)
    assert signature(rows) == signature(synthetic_rows(profile))
    users, tracks, playlists, n = SIZES[profile]
    assert [len(batch) for batch in rows] == [users, tracks, playlists, playlists * n]
    assert len({(row["playlist_id"], row["musica_id"]) for row in rows[-1]}) == playlists * n
