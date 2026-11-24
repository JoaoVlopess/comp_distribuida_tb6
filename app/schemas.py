from datetime import datetime
from typing import Annotated

from pydantic import (
    BaseModel, BeforeValidator, ConfigDict, EmailStr, Field, StringConstraints,
    model_validator,
)

MAX_ID = 2**63 - 1
Id = Annotated[int, Field(gt=0, le=MAX_ID)]
Positivo = Annotated[int, Field(gt=0, le=2**31 - 1)]
Idade = Annotated[int, Field(ge=0, le=120)]
Nome150 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
Nome200 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Genero = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Descricao = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
Email = Annotated[
    EmailStr, Field(max_length=254),
    BeforeValidator(lambda value: value.strip().lower() if isinstance(value, str) else value),
]
Musicas = Annotated[list[Id], Field(min_length=1)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Patch(Input):
    @model_validator(mode="after")
    def exigir_campo(self):
        if not self.model_fields_set:
            raise ValueError("Informe ao menos um campo para atualizar")
        return self


class UsuarioCriar(Input):
    nome: Nome150
    idade: Idade
    email: Email
    ativo: bool


class UsuarioAtualizar(Patch):
    nome: Nome150 = None
    idade: Idade = None
    email: Email = None
    ativo: bool = None


class MusicaCriar(Input):
    nome: Nome200
    artista: Nome200
    album: Nome200 | None = None
    genero: Genero
    duracao_segundos: Positivo
    ano_lancamento: Positivo | None = None


class MusicaAtualizar(Patch):
    nome: Nome200 = None
    artista: Nome200 = None
    album: Nome200 | None = None
    genero: Genero = None
    duracao_segundos: Positivo = None
    ano_lancamento: Positivo | None = None


class PlaylistInput(Input):
    @model_validator(mode="after")
    def musicas_unicas(self):
        ids = self.musica_ids
        if ids is not None and len(ids) != len(set(ids)):
            raise ValueError("A playlist não pode repetir músicas")
        return self


class PlaylistCriar(PlaylistInput):
    nome: Nome150
    descricao: Descricao | None = None
    publica: bool
    usuario_id: Id
    musica_ids: Musicas


class PlaylistAtualizar(Patch, PlaylistInput):
    nome: Nome150 = None
    descricao: Descricao | None = None
    publica: bool = None
    musica_ids: Musicas = None


class Output(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UsuarioOut(Output):
    id: int
    nome: str
    idade: int
    email: str
    ativo: bool
    criado_em: datetime


class MusicaOut(Output):
    id: int
    nome: str
    artista: str
    album: str | None
    genero: str
    duracao_segundos: int
    ano_lancamento: int | None


class PlaylistOut(Output):
    id: int
    nome: str
    descricao: str | None
    publica: bool
    usuario_id: int
    musica_ids: list[int]
    criada_em: datetime
