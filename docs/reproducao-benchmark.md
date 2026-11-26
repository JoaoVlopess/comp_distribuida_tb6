# Reprodução da campanha Locust

## Preparação e execução

Use o Docker Compose do repositório. Aplique o schema e execute os testes de rede conforme o README. Feche cargas locais concorrentes antes da coleta e use a mesma máquina para retomar uma campanha.

A campanha publicada registra a versão anterior à correção de instantâneo de leitura. Os cinco arquivos medidos que mudaram na auditoria estão em `results/audit/measured-source/`. Para medir a versão atual, use um novo diretório de pilotos e outro de campanha. A auditoria histórica lê os arquivos originais sem regravá-los.

```sh
docker compose config --quiet
docker compose --profile tools build rest tools
python -m benchmark.run_benchmarks pilots --cpu-model "Modelo real do processador"
python -m benchmark.run_benchmarks official --cpu-model "Modelo real do processador" --pilot-dir results/pilots/<máquina>/<campanha>
```

Os pilotos cobrem 4 × 3 combinações a 5 usuários com 8 s de aquecimento e 8 s de medição. A etapa oficial inicia somente quando os doze pilotos da mesma máquina, massa, imagens e código aprovam. O orquestrador imprime a estimativa a partir dos tempos observados nos pilotos. A massa padrão tem 1.000 usuários, 10.000 músicas, 2.000 playlists e 40.000 vínculos. O perfil `--profile reduzida` deve ser escolhido antes da campanha e em ambos os comandos se os pilotos indicarem necessidade.

A etapa inicial contém 36 rodadas, com os três cenários em 10, 50 e 100 usuários, uma repetição por célula e ordem dos protocolos sorteada com semente 602026. A rampa usa `ceil(usuários/5)` usuários/s. São 15 s até o início da janela de 45 s e 2 s de recuperação, além do reset, da inicialização da API e da drenagem. O intervalo após cada tarefa é 50 ms. O cenário C3 usa e-mails únicos por rodada, usuário virtual e sequência. A base é restaurada a cada rodada e pode crescer em velocidades diferentes durante C3.

Para retomar sem sobrescrever rodadas completas, acrescente `--campaign-dir results/official/<máquina>/<campanha>` ao mesmo comando. Use `--repetitions 2` ou `3` para acrescentar etapas completas com parâmetros idênticos. Um ensaio incompleto é preservado em `incomplete/` antes da nova tentativa. Os serviços do laboratório são alternados um de cada vez.

## Medição e auditoria

C1 lista todos os usuários e todos os campos. C2 sorteia uma playlist por iteração com gerador independente por usuário virtual e retorna todas as músicas na ordem registrada. C3 cria um usuário válido e valida os valores devolvidos. GraphQL seleciona exatamente os atributos dos DTOs equivalentes.

A latência começa imediatamente antes da chamada do cliente e termina após recebimento e desserialização. Inclui construção/serialização pelo cliente, transporte, execução da API e leitura da resposta. A validação semântica posterior, espera de 50 ms, WSDL e inicialização do servidor ficam fora da medição. O cálculo de `ByteSize()` no gRPC ocorre antes do retorno do cliente. Chamadas iniciadas durante a janela são acompanhadas até terminar na drenagem. Cada invocação gera um evento Locust, inclusive erros HTTP, `errors` GraphQL, Fault SOAP, gRPC não OK e divergências semânticas.

O tamanho é corpo JSON REST, corpo XML com envelope SOAP, corpo JSON com envelope GraphQL ou tamanho serializado Protobuf. Cabeçalhos, frames HTTP/2 e demais bytes de transporte ficam fora. Tamanhos desconhecidos ficam em branco nas amostras. A média por rodada usa os corpos bem-sucedidos conhecidos. O equivalente nativo Locust apresenta 0 para chamadas cujo corpo é desconhecido.

O monitor amostra API, PostgreSQL e gerador com `docker stats`. O percentual de CPU segue a unidade do Docker, em que 100% equivale aproximadamente a uma CPU lógica ocupada durante a amostra. A janela exige concorrência observada, usuários previstos e saneamento de temporização. Memória crítica, OOM, reinícios e falha de instrumentação interrompem a coleta. Erros da API registrados numa rodada íntegra entram na taxa de falhas.

```sh
python -m pip install pandas==2.3.1 matplotlib==3.10.5
python -m benchmark.analyze_results results/official/<máquina>/<campanha>
```

A análise lê as amostras comprimidas, verifica a contagem e somas contra as estatísticas do Locust e um manifesto SHA-256, salva `audit.json` e gera `processed/rounds.csv`, `processed/comparison.csv` e figuras em `charts/`. O resumo nativo do Locust reconstrói contagens, somas e histograma a partir da janela estável. O horário e a duração experimentais vêm de `timing.json`. `Taxa de falhas = 100 × falhas / chamadas`. `RPS de sucesso = sucessos / duração efetiva`. A tabela consolidada distingue mediana das rodadas, média de latência ponderada pelo total, e percentis combinados a partir das amostras individuais. Cada painel usa escala vertical própria. Quando há várias repetições, as barras mostram o intervalo mínimo–máximo entre rodadas. Valores sem telemetria ficam em branco. Campanhas de máquinas diferentes mantêm diretórios independentes.

| Evidência | Local |
|---|---|
| Ambiente, imagens, versões e hashes de código | `environment.json` |
| Matriz e parâmetros fixados | `plan.csv` e `raw/<id>/parameters.json` |
| Cardinalidades, intervalos de IDs, índices e tamanho do PostgreSQL | `database_before.json` e `database_after.json` por rodada |
| Amostras e registros originais | `samples.csv.gz`, `locust_stats.json`, `timing.json`, `locust.log`, `api.log` |
| CPU e memória | `resources.json` e colunas por serviço no CSV consolidado |
| Escritas reconciliadas | `writes.json` nas rodadas C3 |
| Auditoria e figuras | `audit.json`, `processed/`, `charts/` |
