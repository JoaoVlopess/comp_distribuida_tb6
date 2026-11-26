# Roteiro de apresentação e demonstração

## Abertura e arquitetura

1. Identificar a equipe na capa. Os nomes e matrículas dependem de confirmação dos integrantes.
2. Explicar o escopo do enunciado. O serviço gerencia usuários, músicas, playlists e suas relações. São 18 operações de negócio expostas em quatro interfaces.
3. No modelo, destacar dono imutável, chave composta e posição. A cardinalidade mínima depende do serviço, que grava a playlist e a associação na mesma transação.
4. Na arquitetura, seguir a chamada do cliente ao adaptador, ao domínio e ao PostgreSQL. Explicar que validação, índices e dados são comuns.

## Demonstração

Com a base funcional e as quatro APIs saudáveis, apresente a mesma operação em Python. Os slides mostram chamadas executáveis para `obter_usuario(1)`. A captura de rede equivalente está em `results/validation/`.

- REST · abrir o Swagger e consultar `GET /usuarios/1`.
- SOAP 1.1 · mostrar WSDL, enviar `obterUsuario` pelo Zeep e apontar o envelope do retorno.
- GraphQL · executar `usuario(id: "1") { id nome idade email ativo criadoEm }`.
- gRPC · mostrar o RPC `ObterUsuario` em `protos/music_service.proto` e invocar o stub.
- Relação · mostrar que `Estudos` contém Música A antes de Música B. Explicar como a consulta inversa usa o índice por música.

## Defesa dos resultados

O [relatório de análise](../docs/analise-desempenho.md) traz uma fala de 20 a 40 segundos por grupo de figuras. Use a nota do apresentador em cada slide para retomar a métrica, o que foi observado e os fatores que podem explicar o comportamento.

## Entrega pelo Google Drive

1. Completar nomes e matrículas na capa.
2. Enviar o PPTX ao Google Drive e abrir com Apresentações Google. Se necessário, usar **Arquivo → Salvar como Apresentações Google** para obter uma cópia nativa.
3. Conferir fontes e gráficos na cópia importada. Configurar o compartilhamento exigido pela disciplina e testar o link com uma conta que possa acessá-lo.
