from datetime import datetime

from sqlalchemy import (
    BigInteger, CheckConstraint, DateTime, ForeignKey, Identity, Integer,
    String, UniqueConstraint, func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Usuario(Base):
    __tablename__ = "usuarios"
    __table_args__ = (
        CheckConstraint("idade BETWEEN 0 AND 120", name="ck_usuario_idade"),
        UniqueConstraint("email", name="uq_usuario_email"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    nome: Mapped[str] = mapped_column(String(150))
    idade: Mapped[int]
    email: Mapped[str] = mapped_column(String(254))
    ativo: Mapped[bool]
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Musica(Base):
    __tablename__ = "musicas"
    __table_args__ = (
        CheckConstraint("duracao_segundos > 0", name="ck_musica_duracao"),
        CheckConstraint("ano_lancamento > 0", name="ck_musica_ano"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    nome: Mapped[str] = mapped_column(String(200))
    artista: Mapped[str] = mapped_column(String(200))
    album: Mapped[str | None] = mapped_column(String(200))
    genero: Mapped[str] = mapped_column(String(80))
    duracao_segundos: Mapped[int]
    ano_lancamento: Mapped[int | None]


class PlaylistMusica(Base):
    __tablename__ = "playlist_musicas"
    __table_args__ = (
        UniqueConstraint("playlist_id", "posicao", name="uq_playlist_posicao"),
        CheckConstraint("posicao >= 0", name="ck_playlist_posicao"),
    )

    playlist_id: Mapped[int] = mapped_column(
        ForeignKey("playlists.id", ondelete="CASCADE"), primary_key=True,
    )
    musica_id: Mapped[int] = mapped_column(
        ForeignKey("musicas.id", ondelete="RESTRICT", name="fk_vinculo_musica"),
        primary_key=True, index=True,
    )
    posicao: Mapped[int]


class Playlist(Base):
    __tablename__ = "playlists"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    nome: Mapped[str] = mapped_column(String(150))
    descricao: Mapped[str | None] = mapped_column(String(500))
    publica: Mapped[bool]
    criada_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="RESTRICT", name="fk_playlist_usuario"), index=True,
    )
    vinculos: Mapped[list[PlaylistMusica]] = relationship(
        lazy="selectin", order_by=PlaylistMusica.posicao, passive_deletes="all",
    )

    @property
    def musica_ids(self):
        return [v.musica_id for v in self.vinculos]
