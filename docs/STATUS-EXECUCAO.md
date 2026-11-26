# Estado da execução

## Retomada da campanha comparativa · 26/11/2026

- Workspace confirmado em `C:\compDist\trab6\comp_distribuida_tb6`, branch `main` e HEAD `a5e9f396841cf5d8a07138d0b26a75da7994fa49`. A expansão Java e as alterações locais foram encontradas na árvore de trabalho.
- Às 01h50 de Fortaleza, a coleta original tinha 13 de 72 rodadas concluídas e `python-graphql-c1-010-r1` interrompida durante a carga. A auditoria parcial reapurou 56.732 tentativas, 821 falhas e zero divergências semânticas. Os 156 hashes primários e os 76 hashes de código conferiram.
- O Docker Desktop estava operacional. O projeto experimental estava parado e os quatro IDs de imagem, os XMLs de validação, o identificador de máquina, os 24 pilotos e o plano coincidiram com o inventário. O Engine 29.4.3 e o kernel WSL2 6.6.114.1 coincidiram. A VM reportou 7.990.738.944 bytes de RAM, contra 7.990.714.368 bytes no inventário original.
- A retomada iniciou às 01h50min58s de Fortaleza pelo argumento `--campaign-dir`. O orquestrador preservou os 13 marcadores existentes, arquivou a rodada interrompida em `incomplete/` e completou as 59 pendentes até 03h05min46s. [Registro de retomada](../results/multilang/official/9d10f1cf65d0/20261124T130751Z/retomada/retomada.json)
- A campanha fechou com **72/72 rodadas válidas, 859.387 tentativas, 858.560 sucessos, 827 timeouts (0,09623%) e zero divergências semânticas**. Os 76 hashes de fonte, 821 hashes primários e 222 hashes derivados conferiram na consolidação ou na reapuração correspondente. Os 156 hashes do checkpoint anterior à retomada também foram verificados, incluindo os seis arquivos arquivados da tentativa parcial. [Auditoria comparativa](multilang/auditoria.md) · [Reapuração](../results/multilang/official/9d10f1cf65d0/20261124T130751Z/independent-audit.json)

## Entregáveis Python × Java

- [PPTX final](../presentation/multilang/TRABALHO6_PYTHON_JAVA.pptx) com 32 slides e notas, 27 gráficos nativos e quatro tabelas editáveis. A validação local reconciliou 648 valores dos gráficos com a evidência auditada.
- [Overview](multilang/TRABALHO6_OVERVIEW_PYTHON_JAVA.pdf) com 10 páginas e [defesa técnica](multilang/TRABALHO6_DEFESA_PYTHON_JAVA.pdf) com 45 páginas e 36 perguntas. Os slides e páginas foram renderizados e revisados.
- [Diagramas Draw.io e Mermaid](multilang/diagramas/README.md), [guia de demonstração](multilang/demonstracao.md), [roteiro oral](../presentation/multilang/roteiro.md) e [análise de desempenho](multilang/analise-desempenho.md). A análise vincula os CSVs aos 219 gráficos oficiais por cenário, linguagem e tecnologia.
- A identificação da equipe, o teste de importação no Google Slides e o compartilhamento no Google Drive permanecem pendentes. A publicação no GitHub aguarda autorização.

## Preparação para publicação

- A revisão foi feita em `main`, HEAD `a5e9f39`, com índice e checkout de verificação em `.tmp/`. O conjunto elegível inclui o acervo Python, as fontes Java, os dados brutos e derivados, as evidências e os entregáveis. Os caches, dependências locais, arquivos `.env` e rascunhos permanecem excluídos.
- A verificação de credenciais distinguiu referências a variáveis de ambiente e senhas de exemplo do PostgreSQL usadas no laboratório e no guia histórico. Os atributos do Git preservam os bytes das fontes medidas, dos manifestos e dos artefatos.

```powershell
git add -A -- .
git diff --cached --stat
git commit -m "Finaliza Trabalho 6 com comparacao Python e Java"
git push origin main
```

## Expansão Python × Java

- Workspace confirmado em `C:\compDist\trab6\comp_distribuida_tb6`. Branch `main`, commit local e remoto `a5e9f396841cf5d8a07138d0b26a75da7994fa49` antes da expansão.
- O Compose isolado iniciou as quatro APIs Python e as quatro APIs Java. Os clientes originais conseguiram consultar um usuário nas quatro interfaces Java e obtiveram o mesmo registro normalizado. Os resultados desta expansão ficam em `results/multilang/`.
- A versão multilíngue passou em **270 testes pytest** e **8 testes JUnit**, incluindo 248 casos F01–F31, duas regressões JDBC e comparações cruzadas. [JUnit pytest](../results/multilang/validation/pytest.xml) · [Matriz funcional](../results/multilang/validation/functional-matrix.csv)
- A execução inicial identificou a precedência do Fault genérico de Spring-WS e foi repetida após a correção. Foram reavaliados também domínios de e-mail IDNA. A coleta inicial de diagnóstico tem três pilotos completos e 1.727 tentativas, em `results/multilang/pilots/9d10f1cf65d0/20261124T123129Z`.
- [Pilotos das imagens finais](../results/multilang/pilots/9d10f1cf65d0/20261124T124818Z/independent-audit.json) auditados com 24/24 rodadas, 12.513 chamadas e zero falhas. Prontidão mediana de 3,32 s em Python e 14,26 s em Java.
- A [campanha oficial comparativa](../results/multilang/official/9d10f1cf65d0/20261124T130751Z/plan.csv) começou às 10h07 de 24/11/2026, horário de Fortaleza. O plano de 72 rodadas foi concluído na retomada descrita acima. A [análise](multilang/analise-desempenho.md) traz 36 pares, tabelas de progressão por carga e interpretação da telemetria.
- [Arquitetura](multilang/arquitetura.md), [contrato](multilang/contrato-funcional.md), [metodologia](multilang/reproducao.md) e [auditoria da expansão](multilang/auditoria.md).

## Auditoria inicial

- Raiz confirmada em `C:\compDist\trab6\comp_distribuida_tb6`, branch `main`, HEAD `a016ebbaa8bfc19e9242ed5faacef22a0f0cb513`, árvore inicialmente limpa.
- O remoto aponta para `JoaoVlopess/comp_distribuida_tb6`. O repositório continha o enunciado de sete páginas, o guia e o levantamento de requisitos. `main.py` estava vazio.
- A seção 9.2 do guia numera F01–F23. Os oito casos adicionais F24–F31 serão definidos a partir das regras explícitas da missão.
- Host com Intel Core Ultra 7 155H (16 núcleos, 22 lógicos). Docker Desktop 29.4.3, Compose 5.1.3, WSL2 6.6.114.1 com 7.620 MiB de RAM e 2.048 MiB de swap observados. Nenhum contêiner externo em execução na auditoria.
- PostgreSQL 17.11 escolhido pela imagem existente e pelo suporte a BIGINT, identidade e transações. Quatro serviços com 1 vCPU e 512 MiB cada.

## Implementação e validação

- Implementados modelos PostgreSQL, repositório SQLAlchemy, validação Pydantic, contrato compartilhado e as quatro interfaces. Contrato gRPC acompanhado dos stubs gerados. Swagger, WSDL e schema GraphQL disponíveis.
- O Spyne 2.14.0 falhou ao importar em Python 3.13.6. O protótipo validador com Zeep, WSDL e chamada SOAP 1.1 passou na imagem Python 3.11.13. Foi fixado graphql-core 3.2.8 por compatibilidade com Strawberry 0.299.0.
- `docker compose config --quiet`, build das imagens, seed, PostgreSQL 17.11 e healthchecks das quatro APIs executados com sucesso no Windows/WSL2.
- `docker compose run --rm --no-deps tools python -m pytest -q --tb=short --junitxml=results/validation/pytest.xml` aprovou **140 testes**. Implementados 16 unitários e 31 casos de rede por protocolo. Dois testes SOAP foram ajustados para verificar com XML direto os erros que o Zeep evita na origem.

## Campanha histórica Python concluída

- [Pilotos auditados](../results/pilots/9d10f1cf65d0/20261124T010854Z/audit.json) com 12/12 rodadas, 6.078 chamadas e zero falhas. Massa principal de 1.000 usuários, 10.000 músicas, 2.000 playlists e 40.000 vínculos, semente 602026.
- [Inventário da campanha](../results/official/9d10f1cf65d0/20261124T012040Z/environment.json) registra código, imagens e versões na máquina `9d10f1cf65d0`. Windows 11, Intel Core Ultra 7 155H, 15,37 GiB de RAM visível no host e 7,44 GiB na VM Docker. Campanha iniciada em 23/11/2026 às 22h20 no fuso de Fortaleza, com estimativa de 60,8 min baseada nos pilotos.
- [Auditoria oficial](../results/official/9d10f1cf65d0/20261124T012040Z/audit.json) validou 36/36 rodadas, 224.276 chamadas, 403 timeouts de leitura do SOAP e zero falhas semânticas. Todos os hashes de insumos primários conferem. Uma repetição por célula para preservar o prazo de montagem e revisão da apresentação.
- SOAP com 100 usuários registrou 391 timeouts em C1, seis em C2 e seis em C3. A rodada de C1 preservou 100 usuários e janela de 45 s, com CPU média da API de 100,47% e do gerador de 15,26%. No C3 a 100, o banco registrou dez inserções além dos sucessos percebidos pelo cliente no aquecimento e na medição.
- [CSV por rodada](../results/official/9d10f1cf65d0/20261124T012040Z/processed/rounds.csv), [comparação consolidada](../results/official/9d10f1cf65d0/20261124T012040Z/processed/comparison.csv) e 13 figuras em `charts/`. O procedimento de reprodução preserva a matriz, usa o seed identificado e permite retomada.

## Entregáveis da etapa Python

- [Apresentação PPTX](../presentation/TRABALHO6_COMPUTACAO_DISTRIBUIDA.pptx) com 21 slides, notas do apresentador e 16 gráficos com dados incorporados.
- [Guia de defesa PDF](TRABALHO6_GUIA_DEFESA_TECNICA.pdf) com análise de curvas, 13 figuras e 30 perguntas técnicas. [Roteiro](../presentation/roteiro.md) e [análise dos resultados](analise-desempenho.md).
- As quatro APIs e o PostgreSQL ficaram saudáveis com o seed funcional restaurado. [Exemplo de equivalência](../results/validation/equivalencia-exemplo.json), mensagens SOAP, WSDL, OpenAPI, chamada gRPC e mutation GraphQL gravados em `results/validation/`.
- Alterações locais em `main`, HEAD inicial `a016ebbaa8bfc19e9242ed5faacef22a0f0cb513`. As referências originais da equipe foram preservadas.

## Pendências

Nomes e matrículas precisam ser confirmados. A publicação e o compartilhamento no Google Drive dependem de autorização. As plataformas Linux e macOS não foram testadas como hosts.

## Auditoria independente

O [relatório final](AUDITORIA_FINAL_TRABALHO6.md) confronta requisitos, fonte, rede, resultados e entregáveis. A [versão corrigida](../results/audit/pytest-post-audit.xml) aprovou 142 testes em um projeto Compose isolado. A campanha histórica e seus hashes foram preservados. As cinco fontes históricas alteradas durante a revisão estão em `results/audit/measured-source/`.
