"""Massa fictícia determinística e estado verificável da base."""
import argparse
import hashlib
import json
import random
from datetime import datetime, timezone

from sqlalchemy import func, insert, select, text

from app.database import Session, engine
from app.models import Base, Musica, Playlist, PlaylistMusica, Usuario

SEED = 602026
FIXED_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)
SIZES = {"funcional": (2, 3, 2, 2), "reduzida": (100, 1000, 200, 10),
         "principal": (1000, 10000, 2000, 20)}
TABLES = (Usuario, Musica, Playlist, PlaylistMusica)


def synthetic_rows(profile):
    users, tracks, playlists, links = SIZES[profile]
    rng = random.Random(SEED)
    functional = profile == "funcional"
    return (
        [{
            "nome": ["Ana", "Bruno"][i-1] if functional else f"Usuário {i:04d}",
            "idade": [22, 25][i-1] if functional else 18 + i % 60,
            "email": f"seed-{i}@example.com", "ativo": i % 2 == 1, "criado_em": FIXED_TIME,
        } for i in range(1, users + 1)],
        [{
            "nome": f"Música {chr(64+i)}" if functional else f"Música {i:05d}",
            "artista": f"Artista {1 + (i-1) % 200}", "genero": ["Jazz", "MPB", "Rock"][i % 3],
            "duracao_segundos": 90 + i % 300, "album": f"Álbum {i % 200}" if i % 2 else None,
            "ano_lancamento": 1980 + i % 46 if i % 3 else None,
        } for i in range(1, tracks + 1)],
        [{
            "nome": ["Estudos", "Treino"][i-1] if functional else f"Playlist {i:04d}",
            "descricao": f"Coleção {i}" if i % 2 else None,
            "publica": i % 2 == 0, "usuario_id": 1 + (i-1) % users, "criada_em": FIXED_TIME,
        } for i in range(1, playlists + 1)],
        [{
            "playlist_id": i, "musica_id": track, "posicao": position,
        } for i in range(1, playlists + 1)
          for position, track in enumerate([i, i+1] if functional else rng.sample(range(1, tracks+1), links))],
    )


def signature(rows):
    data = json.dumps(rows, sort_keys=True, ensure_ascii=False, default=str, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def reset(profile):
    if (engine.url.database, engine.url.username) != ("music_tb6", "music"):
        raise ValueError("Reset limitado à base music_tb6 com o usuário music")
    rows = synthetic_rows(profile)
    with Session.begin() as session:
        session.execute(text("TRUNCATE playlist_musicas, playlists, musicas, usuarios RESTART IDENTITY"))
        for table, batch in zip(TABLES, rows, strict=True):
            session.execute(insert(table).execution_options(render_nulls=True), batch)
    return {"profile": profile, "seed": SEED, "sha256": signature(rows),
            "links_per_playlist": SIZES[profile][3]}


def state():
    with Session.begin() as session:
        counts = {
            table.__tablename__: session.scalar(select(func.count()).select_from(table))
            for table in TABLES
        }
        ids = {
            table.__tablename__: list(session.execute(select(func.min(table.id), func.max(table.id))).one())
            for table in TABLES[:3]
        }
        db = session.execute(text(
            "SELECT pg_database_size(current_database()), current_setting('server_version')"
        )).one()
        indices = session.execute(text(
            "SELECT indexname, indexdef FROM pg_indexes "
            "WHERE schemaname='public' ORDER BY indexname"
        )).all()
    return {"counts": counts, "id_ranges": ids, "database_bytes": db[0], "postgres": db[1],
            "indexes": dict(indices)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=(*SIZES, "estado"))
    parser.add_argument("--reset-experimental", action="store_true")
    args = parser.parse_args()
    if args.profile != "estado":
        if not args.reset_experimental:
            parser.error("Informe --reset-experimental para substituir os dados experimentais.")
        Base.metadata.create_all(engine)
        metadata = reset(args.profile)
    else:
        metadata = {}
    print(json.dumps({**metadata, **state()}, ensure_ascii=False))
