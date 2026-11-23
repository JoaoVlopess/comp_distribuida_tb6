# Parte 1 — Requisitos oficiais e delimitação do escopo

> Projeto: **Music Service — REST × SOAP × GraphQL × gRPC**
> Disciplina: Computação Distribuída — Prof. Nabor C. Mendonça
> Fontes: enunciado em PDF (7 páginas) e `GUIA_COMPLETO_TRABALHO_6_COMPUTACAO_DISTRIBUIDA.md`
> Status: **Parte 1 concluída, faltando apenas os nomes dos integrantes e responsáveis**

Este documento registra **o que o professor exige**, **o que fica fora do escopo** e **quais decisões de base** a equipe adotou. Tudo o que não aparece no PDF está marcado como decisão da equipe, para não ser apresentado como exigência.

---

## 1. O que o PDF exige (leitura das páginas 2 a 7)

| Página | Conteúdo | Consequência para o projeto |
|---|---|---|
| 2 | Contexto: SOAP [1], REST [2][3], GraphQL [4] e gRPC [5] como alternativas | As quatro tecnologias são obrigatórias, nenhuma é opcional |
| 3 | Grupos de **2 a 3 alunos**: (1) pesquisar origem, características, vantagens e desvantagens; (2) especificar e implementar **um serviço de streaming de músicas** com **cada** tecnologia; (3) **testes de carga** sob **diferentes cargas** | Quatro interfaces executáveis e benchmark com mais de um nível de carga |
| 4 | Entregável: **slides no Google Drive** com integrantes, teoria de cada tecnologia, **código na mesma linguagem**, análise crítica (implementação + carga) e **gráficos** | O código é meio, mas a entrega formal são os slides |
| 5 | Serviço gerencia (criar, consultar, alterar, remover) **usuários, músicas e playlists**, conforme o diagrama | CRUD completo das 3 entidades |
| 6 | Cinco consultas que os clientes devem conseguir fazer | Operações de listagem e de relacionamento obrigatórias |
| 7 | Referências [1]–[7] | Base bibliográfica dos slides |

### 1.1. Leitura do diagrama (página 5)

```
<<coleção>> Usuários ──0..*──► Usuário {ID, Nome, Idade}
                                   │
                                  1..1
                                   ▼
                        <<coleção>> Playlists ──0..*──► Playlist {ID, Nome}
                                                            │  0..*
                                                            │
<<coleção>> Músicas ──0..*──► Música {ID, Nome, Artista} ◄──┘  1..*
```

Interpretação adotada:

1. Cada **usuário** possui **exatamente uma coleção** de playlists (1..1). Essa coleção pode ter **0 ou mais** playlists. Logo, cada playlist pertence a **um único usuário**.
2. Cada **playlist** referencia **1 ou mais músicas** (cardinalidade mínima 1, que precisa ser garantida pelo serviço).
3. Cada **música** pode aparecer em **0 ou mais** playlists. É uma relação N:M, que deve ser navegável **nos dois sentidos**.
4. Os estereótipos `<<coleção>>` indicam que o professor modelou o serviço como **recursos e coleções de recursos**. Para a apresentação, isso tem uma leitura útil: em REST, a coleção de playlists **pertencente ao usuário** corresponde naturalmente a `/usuarios/{id}/playlists`. Nas outras tecnologias, a mesma navegação vira uma operação ou um campo.

### 1.2. As cinco consultas obrigatórias (página 6)

| # | Consulta | Tipo |
|---|---|---|
| Q1 | Listar os dados de todos os usuários | Leitura simples |
| Q2 | Listar os dados de todas as músicas | Leitura simples |
| Q3 | Listar todas as playlists de um usuário | Relacionamento 1:N |
| Q4 | Listar todas as músicas de uma playlist | Relacionamento N:M (ida) |
| Q5 | Listar todas as playlists que contêm uma música | Relacionamento N:M (volta) |

---

## 2. Escopo

### 2.1. Dentro do escopo

- CRUD de **Usuário** (`id`, `nome`, `idade`), **Música** (`id`, `nome`, `artista`) e **Playlist** (`id`, `nome`, mais o dono e as músicas).
- As cinco consultas Q1–Q5.
- **Uma única lógica de domínio** compartilhada, exposta por **quatro interfaces**: REST, SOAP (com WSDL), GraphQL e gRPC (com `.proto`).
- Testes funcionais que comprovem que as quatro interfaces fazem **o mesmo trabalho**.
- Testes de carga com **pelo menos dois níveis** de concorrência (o plano recomendado tem quatro: 1, 10, 50 e 100 clientes).
- Gráficos gerados **somente** a partir de dados medidos.
- Slides compartilhados no Google Drive (entrega formal).

### 2.2. Fora do escopo

O PDF não pede os itens abaixo e eles **não serão implementados**:

- Reprodução ou transmissão de áudio, upload de MP3 ou de capas, player.
- Autenticação, autorização, contas ou assinaturas.
- Front-end ou interface web própria (as UIs automáticas, como Swagger ou o playground GraphQL, são aceitáveis).
- Streaming gRPC (server, client ou bidirecional): RPCs **unários** cobrem todas as operações.
- TLS ou implantação em nuvem.

### 2.3. O que o PDF **não** define (decisão da equipe, nunca apresentar como exigência)

Prazo, número de slides, linguagem, framework, banco de dados, ferramenta de benchmark, métricas, volume de dados, número de usuários simulados e entrega de repositório.

---

## 3. Decisões de base da equipe

| # | Decisão | Justificativa | Natureza |
|---|---|---|---|
| D1 | **Python** em todos os servidores, clientes e exemplos | Atende ao requisito de "mesma linguagem" (p. 4) e tem bibliotecas maduras para as 4 tecnologias | Escolha da equipe, permitida pelo PDF |
| D2 | Versão do Python: **3.13.7** (o `venv/` já existente) | Já instalado no ambiente de trabalho | Escolha da equipe |
| D3 | REST: FastAPI + Uvicorn | Rotas HTTP e OpenAPI automática | Recomendado pelo guia |
| D4 | SOAP: Spyne (`Soap11`) + WSGI; cliente Zeep | Gera o WSDL a partir do código | Recomendado; declarar **SOAP 1.1** nos slides |
| D5 | GraphQL: Strawberry + FastAPI, em **processo separado** do REST | Schema tipado; permite medir isoladamente | Recomendado |
| D6 | gRPC: `grpcio` + `grpcio-tools`, apenas RPCs unários | Contrato `.proto` e código gerado | Recomendado |
| D7 | PostgreSQL 16 em Docker Compose + SQLAlchemy 2.x síncrono | Relacional, com FKs e transações; o Docker 28.5 já está disponível | Recomendado |
| D8 | Testes: pytest. Carga: Locust (gRPC com cliente customizado). Análise: pandas + matplotlib | Uma única ferramenta de carga para os 4 protocolos | Recomendado |
| D9 | Portas: REST `8001`, GraphQL `8002`, SOAP `8003`, gRPC `50051` | Processos independentes, medidos um de cada vez | Recomendado |
| D10 | Nomes de operação: `snake_case` no domínio e convenção nativa em cada interface (camelCase no SOAP/GraphQL, PascalCase no gRPC) | Consistência dentro de cada tecnologia | Escolha da equipe |

### 3.1. Regra de comparação (vale para todas as partes)

> **Uma lógica funcional, quatro interfaces de comunicação.** Os adaptadores REST, SOAP, GraphQL e gRPC apenas **traduzem** mensagens e chamam a mesma camada de serviços. Não pode haver SQL nem regra de negócio dentro de um adaptador. Nos benchmarks, as quatro interfaces devem retornar os **mesmos dados**, com os **mesmos campos**, sem paginação em apenas uma delas.

---

## 4. Matriz de rastreabilidade

Preencher a coluna **Responsável** com os nomes da equipe.

| ID | Requisito | Origem | Evidência a produzir | Parte do guia | Responsável | Status |
|---|---|---|---|---|---|---|
| R01 | Grupo de 2–3 alunos | p. 3 | Slide de identificação | 12 | _a definir_ | ☐ |
| R02 | Estudo das 4 tecnologias (origem, características, prós e contras) | p. 3 e 4 | Slides 05–09 + referências | 12 | _a definir_ | ☐ |
| R03 | Serviço com usuários, músicas e playlists relacionados conforme o diagrama | p. 5 | Modelo de dados + banco populado | 2, 4 | _a definir_ | ☐ |
| R04 | CRUD das 3 entidades | p. 5 | 15 operações testadas em cada API | 4–9 | _a definir_ | ☐ |
| R05 | Consultas Q1–Q5 | p. 6 | 5 operações testadas em cada API | 4–9 | _a definir_ | ☐ |
| R06 | Implementação nas 4 tecnologias | p. 3 | 4 servidores executáveis + clientes | 5–8 | _a definir_ | ☐ |
| R07 | Testes de carga com diferentes cargas | p. 3 | Plano, CSVs brutos e consolidados | 10 | _a definir_ | ☐ |
| R08 | Exemplos de código na mesma linguagem | p. 4 | Trechos Python dos 4 mecanismos nos slides | 5–8, 12 | _a definir_ | ☐ |
| R09 | Análise crítica da experiência de implementação | p. 4 | Matriz de observações reais | 11 | _a definir_ | ☐ |
| R10 | Análise crítica dos testes de carga | p. 4 | Interpretação fundamentada nos dados | 11 | _a definir_ | ☐ |
| R11 | Gráficos dos resultados | p. 4 | PNGs gerados por script a partir do CSV | 11 | _a definir_ | ☐ |
| R12 | Slides compartilhados no Google Drive | p. 4 | Link validado em outra conta | 12 | _a definir_ | ☐ |

---

## 5. Checklist do entregável (p. 4)

- [ ] Identificação de todos os integrantes.
- [ ] SOAP: origem, características, vantagens e desvantagens.
- [ ] REST: origem, características, vantagens e desvantagens.
- [ ] GraphQL: origem, características, vantagens e desvantagens.
- [ ] gRPC: origem, características, vantagens e desvantagens.
- [ ] Exemplos de código **em Python** para as quatro tecnologias.
- [ ] Análise crítica da experiência de implementação.
- [ ] Análise crítica baseada nos testes de carga.
- [ ] Gráficos dos testes de carga.

---

## 6. Riscos identificados já nesta etapa

| Risco | Impacto | Mitigação planejada |
|---|---|---|
| **Spyne no Python 3.13**: o Spyne tem manutenção lenta e pode apresentar incompatibilidades com versões novas do Python | Bloquearia a interface SOAP | Na Parte 3, fazer um **protótipo SOAP mínimo** (`ping` + WSDL + chamada via Zeep) **antes** de qualquer outra coisa. Se falhar, usar outro venv com Python 3.11/3.12 ou trocar de biblioteca SOAP, registrando o motivo na análise crítica |
| Ambiente Windows + OneDrive | Sincronização do OneDrive sobre `venv/` e arquivos gerados pode causar lentidão e locks | Manter `venv/`, `results/raw/` e caches no `.gitignore`. Se houver problema, pausar a sincronização durante os benchmarks |
| Servidor, banco e gerador de carga na mesma máquina | Contenção de CPU distorce os resultados | Rodadas sequenciais, monitorar a CPU do Locust e declarar a limitação nos slides |
| Divergência de regras entre interfaces | Benchmark inválido | Contrato funcional único (Parte 2) + testes de equivalência (Parte 9) |
| Usar números "esperados" nos gráficos | Análise acadêmica inválida | Gráficos gerados por script, apenas a partir de CSV medido |

---

## 7. Checklist de conclusão da Parte 1

- [x] Páginas 3 a 6 do PDF lidas e interpretadas (seção 1).
- [x] Confirmado que serão desenvolvidas **quatro interfaces** (seção 2.1, D3–D6).
- [x] Registrado que reproduzir áudio **não** é requisito (seção 2.2).
- [x] Linguagem e regras de comparação definidas (D1, seção 3.1).
- [ ] Cada requisito R01–R12 com um responsável (falta preencher os nomes da equipe na seção 4).

**Resultado:** escopo fechado. A próxima etapa é a **Parte 2**: escrever `docs/contrato-funcional.md` (entidades, cardinalidades, regras de validação e exclusão, as 18 operações e o cenário de seed).
