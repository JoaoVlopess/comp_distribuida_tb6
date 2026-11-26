# Reprodução da campanha Python × Java

Use Docker com contêineres Linux e Python no host. Execute na raiz. O projeto `music-tb6-multilang` usa volume próprio para o banco experimental. Execute uma suíte ou campanha por vez, pois a massa é restaurada entre operações de laboratório.

```powershell
docker compose -p music-tb6-multilang --profile java --profile tools config --quiet
docker compose -p music-tb6-multilang --profile tools build rest tools java-rest
docker compose -p music-tb6-multilang up -d --wait db
docker compose -p music-tb6-multilang run --rm --no-deps tools python -m scripts.seed funcional --reset-experimental
docker compose -p music-tb6-multilang up -d --wait rest soap graphql grpc java-rest java-soap java-graphql java-grpc
docker compose -p music-tb6-multilang run --rm --no-deps -e TEST_MULTILANG=1 tools python -m pytest -q --junitxml=results/multilang/validation/pytest.xml
python -m scripts.verify_multilang results/multilang/validation/pytest.xml results/multilang/validation/functional-matrix.csv
```

Teste JDBC determinístico com o mesmo Java 21 e a mesma rede do laboratório.

```powershell
docker build -f java/Dockerfile --target test -t music-tb6-java-test .
$evidence = Join-Path (Get-Location).Path 'results/multilang/validation'
docker run --rm --network music-tb6-multilang_default -e TEST_POSTGRES_URL=jdbc:postgresql://db:5432/music_tb6 -v "${evidence}:/evidence" music-tb6-java-test sh -c 'mvn -B -ntp -o -Dmaven.repo.local=/opt/maven-repository test && cp target/surefire-reports/TEST-*.xml /evidence'
```

O [orquestrador](../../benchmark/multilang_campaign.py) grava o plano e a versão de cada imagem. `make_plan` determina linguagem, tecnologia, cenário, usuários, repetição e rampa. [targets.py](../../benchmark/targets.py) resolve nome/porta Docker. Para clientes de demonstração no host, informe `REST_URL`, `SOAP_URL`, `GRAPHQL_URL`, `GRPC_TARGET` e as correspondentes variáveis com prefixo `JAVA_`. O [orquestrador de rodada](../../benchmark/run_benchmarks.py) passa o destino ao mesmo cliente por `docker exec -e <variável>=<alvo>`. As portas de publicação em loopback podem ser ajustadas em `.env`.

```powershell
python -m benchmark.multilang_campaign pilots --cpu-model 'Intel Core Ultra 7 155H'
python -m benchmark.multilang_analysis <pasta-dos-pilotos>
python -m scripts.audit_multilang <pasta-dos-pilotos>
python -m benchmark.multilang_campaign official --pilot-dir <pasta-dos-pilotos> --pytest-xml results/multilang/validation/pytest.xml --java-xml results/multilang/validation/TEST-musicservice.service.PlaylistSnapshotTest.xml --cpu-model 'Intel Core Ultra 7 155H'
python -m benchmark.multilang_analysis <pasta-da-campanha>
python -m scripts.audit_multilang <pasta-da-campanha>
```

Os 24 pilotos cobrem C1, C2 e C3 nas oito APIs com cinco usuários, 15 s de aquecimento e oito segundos medidos. A campanha oficial cobre 72 rodadas com 10, 50 e 100 usuários. Linguagens são executadas em pares de mesma carga, cenário e tecnologia, em ordem sorteada com semente 602026. O primeiro par oficial é SOAP C1 com 100 usuários, priorizado pelo histórico. A janela oficial é de 45 s depois de 15 s de aquecimento, com 50 ms de espera por usuário e timeout de 10 s. Logs e tempos de prontidão registram startup separadamente. O relatório de tempo do Locust inclui janelas de cinco segundos do aquecimento.

O pipeline inicia uma API por rodada e monitora CPU e memória da API, PostgreSQL e Locust. Contêineres externos ativos recebem amostragem de CPU para registrar interferência observável. A massa principal contém 1.000 usuários, 10.000 músicas, 2.000 playlists e 40.000 vínculos. Em C3, `writes.json` reconcilia inserções no PostgreSQL com sucessos do cliente durante aquecimento e medição.

`results/multilang/{pilots,official}/<máquina>/<campanha>/` contém plano, inventário, hashes, amostras Gzip, logs, evidências funcionais, CSV por rodada, CSV pareado, auditorias e gráficos. `--campaign-dir` retoma o mesmo plano com imagens, fontes e evidências iguais. Análise parcial exige a opção explícita `--allow-partial` e imprime a cobertura real. A opção `--languages java` produz 36 rodadas Java quando o prazo só permite a comparação exploratória com a campanha Python histórica. As duas campanhas têm versões e ordem de execução próprias.

### Retomar a coleta original de novembro de 2026

Confirme se o processo original está ativo e compare os hashes, IDs de imagem, máquina, plano, evidências e Docker com o inventário antes de iniciar uma retomada. O projeto Compose deve estar disponível para uso exclusivo da campanha. Os XMLs usados como origem ficam na pasta geral de validação e são copiados pelo orquestrador para a campanha. A retomada pula marcadores concluídos e arquiva diretórios parciais em `incomplete/`.

```powershell
$campaign = 'results/multilang/official/9d10f1cf65d0/20261124T130751Z'
$pilot = 'results/multilang/pilots/9d10f1cf65d0/20261124T124818Z'
python -m benchmark.multilang_campaign official --campaign-dir $campaign --pilot-dir $pilot `
    --pytest-xml results/multilang/validation/pytest.xml `
    --java-xml results/multilang/validation/TEST-musicservice.service.PlaylistSnapshotTest.xml `
    --cpu-model 'Intel Core Ultra 7 155H'
python -m benchmark.multilang_analysis $campaign
python -m scripts.audit_multilang $campaign
```

O arquivo `rounds.csv` expressa `failure_rate` em percentagem. `average_content_size` usa bytes por tentativa. `mean_bytes` contabiliza somente respostas bem-sucedidas. HTTP mede o corpo e gRPC mede a mensagem Protobuf serializada. As colunas `mean_ms`, `p50_ms`, `p95_ms` e `p99_ms` cobrem todas as tentativas. As colunas `success_*` e `failure_*` calculam a latência por desfecho. Uma célula de latência vazia indica ausência de observações para o desfecho. A estatística de sucesso/s pode valer zero.

## Atualizar análise, slides e PDFs

Use a pasta auditada como entrada do gerador de conteúdo. O PDF usa ReportLab e Matplotlib. O script JavaScript usa Artifact Tool, tabelas e gráficos editáveis com dados incorporados no PPTX. As figuras sobre métricas incompletas preservam os vazios com os PNGs auditados.

```powershell
New-Item -ItemType Directory -Force .tmp/multilang | Out-Null
python -m presentation.multilang.prepare_evidence <pasta-da-campanha> .tmp/multilang/evidence.json docs/multilang/analise-desempenho.md
python -m presentation.multilang.build_pdfs .tmp/multilang/evidence.json docs/multilang
node presentation/multilang/build_deck.mjs .tmp/multilang/evidence.json presentation/multilang/TRABALHO6_PYTHON_JAVA.pptx .tmp/multilang/pptx
```

O script de PPTX recebe `RUNTIME_NODE_MODULES`, `PRESENTATIONS_SKILL` e `PRESENTATIONS_PYTHON` do runtime local do Codex. Para uma revisão, escolha um novo nome de saída e valide as páginas renderizadas. Os documentos da primeira entrega continuam nas pastas `docs/` e `presentation/`.
