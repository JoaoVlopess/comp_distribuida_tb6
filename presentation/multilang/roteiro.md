# Roteiro de apresentação e demonstração Python × Java

## Abertura

Identificar equipe e a disciplina. Apresentar 18 operações, oito interfaces e 144 exposições. Mostrar a separação de processos por tecnologia, os dois núcleos de domínio e o PostgreSQL comum. Explicar que o dono da playlist é único e imutável, a ordenação vem da posição no vínculo, e as alterações de vínculos usam transações.

Apresente origem e características pelas fontes primárias e ancore prós e contras na implementação. REST usa a interface uniforme de Fielding. SOAP 1.1 usa envelope, XSD e WSDL. GraphQL surgiu no Facebook em 2012 e foi publicado em 2015. gRPC foi aberto pelo Google em 2015 com HTTP/2 e Protocol Buffers. Os quatro exemplos Python cumprem o recorte de linguagem do enunciado. Os quatro exemplos Java mostram a expansão comparativa. [Enunciado original](<../../docs/Trabalho 6 – Comparação de Tecnologias de Invocação de Serviços Remotos.pdf>)

## Mesma operação em oito servidores

Com a massa funcional restaurada, consultar usuário 1 para obter Ana, 22 anos, `seed-1@example.com`, ativo e data UTC. No [cliente Python existente](../../benchmark/clients.py), a configuração de [targets.py](../../benchmark/targets.py) permite manter a mesma chamada normalizada.

```python
from benchmark.clients import CLIENTS, call
from benchmark.targets import LANGUAGES, client_environment

for language in LANGUAGES:
    for protocol, factory in CLIENTS.items():
        with client_environment(language, protocol):
            client = factory()
        try:
            print(language, protocol, call(client, protocol, "obter_usuario", 1))
        finally:
            client.close()
```

| Tecnologia | Operação na rede | Código Java a mostrar |
|---|---|---|
| REST | `GET /usuarios/1` | `RestApi.obterUsuario`, Spring Web e OpenAPI |
| SOAP | `obterUsuario(id=1)` | `SoapApi.obterUsuario`, `@PayloadRoot`, XSD e WSDL |
| GraphQL | `usuario(id: "1") { id nome idade email ativo criadoEm }` | `GraphqlApi.operations` e data fetcher |
| gRPC | `ObterUsuario(IdRequest(id=1))` | `GrpcApi.obterUsuario` e stub oficial |

Mostre os oito registros normalizados. Em seguida, crie por gRPC Java, leia por REST Python e remova por SOAP Python. A prova automatizada também consulta todos os servidores após cada alteração. [Casos de interoperabilidade](../../tests/integration/test_multilang.py)

O [exemplo Java executável](ConsultarUsuario.java) faz as mesmas quatro chamadas, usando o cliente HTTP do JDK e o stub grpc-java. No PowerShell, a partir da raiz e com JDK 21:

```powershell
Push-Location java
.\mvnw.cmd -DskipTests package dependency:build-classpath '-Dmdep.outputFile=target/classpath.txt'
$classPath = 'target/classes;' + (Get-Content -Raw target/classpath.txt).Trim()
java -cp $classPath ../presentation/multilang/ConsultarUsuario.java
java -cp $classPath ../presentation/multilang/ConsultarUsuario.java http://127.0.0.1:8001/usuarios/1 http://127.0.0.1:8003/ http://127.0.0.1:8002/graphql 127.0.0.1:50051
Pop-Location
```

## Metodologia

Mostre a massa, rampa, duração, reset, quotas e timeout. A janela de medição começa depois da prontidão dos servidores e do aquecimento dos usuários. Em C3, explique que o servidor pode confirmar a transação depois de um timeout do cliente. A contagem do banco e a contagem do Locust são registradas separadamente.

## Defesa

Comece pelo gráfico par a par da mesma tecnologia. A seguir, compare os quatro protocolos na mesma linguagem e encerre com o gráfico geral. Cite o cenário, a carga, a duração, o número de tentativas e a unidade antes de interpretar a curva. Em SOAP C1, aponte a taxa de falhas e a vazão de sucesso junto do p95. Conecte CPU, tamanho da resposta e memória aos logs, distinguindo medições de hipóteses. A comparação obtida vale para as pilhas, os contratos e a máquina usados.

Na rodada SOAP C1 com 100 usuários, comece com zero respostas validadas em ambas as pilhas. O tempo de uma tentativa que venceu o prazo é latência de falha. O sucesso tem vazão zero e latência indisponível. Mostre as duas linhas do par, a pressão de CPU, a fila no Waitress e as pausas do Serial GC. Explique que pool, fila Java, SQL, JIT e serialização exigiriam medições próprias para atribuir causa. [Análise de desempenho](../../docs/multilang/analise-desempenho.md) · [Guia da demonstração](../../docs/multilang/demonstracao.md) · [Perguntas da banca](defesa.md)

## Referências

- REST e SOAP. [Fielding, capítulo 5](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm) · [W3C SOAP 1.1](https://www.w3.org/TR/2000/NOTE-SOAP-20000508/)
- GraphQL e gRPC. [Lee Byron, anúncio GraphQL](https://www.graphql.org/blog/2015-09-14-graphql/) · [Especificação GraphQL](https://spec.graphql.org/) · [Google, anúncio gRPC](https://opensource.googleblog.com/2015/02/) · [gRPC Java](https://grpc.io/docs/languages/java/basics/)
- Implementação e experimento. [Contrato](../../docs/multilang/contrato-funcional.md) · [Arquitetura](../../docs/multilang/arquitetura.md) · [Reprodução](../../docs/multilang/reproducao.md) · [Auditoria](../../docs/multilang/auditoria.md)
