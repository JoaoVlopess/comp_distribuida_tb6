# Análise de desempenho Python × Java

**Campanha oficial · 72/72 rodadas · 859.387 tentativas · 858.560 sucessos · 827 falhas (0,096%) · 827 timeouts · 0 divergências semânticas.**

Amostras e CSVs da campanha `20261124T130751Z`.

[CSV por rodada](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/processed/rounds.csv) · [CSV pareado](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/processed/paired.csv) · [Reapuração](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/independent-audit.json)

[Leitura das curvas e limites de causalidade](auditoria.md#leitura-das-curvas-na-defesa)

## Grupo A. Linguagens dentro de cada tecnologia

Maior carga com observação nas duas linguagens em cada cenário. As colunas pareadas seguem a ordem Python / Java.

| Cenário | Tecnologia | VUs | P50 ms | P95 ms | RPS de sucesso | MiB |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | REST | 100 | 2.145,6 / 461,9 | 2.656,1 / 669,1 | 46,0 / 187,1 | 165,8 / 227,8 |
| C1 | SOAP | 100 | 10.008,7 / 10.022,7 | 10.024,8 / 10.038,8 | 0,0 / 0,0 | 130,3 / 383,2 |
| C1 | GraphQL | 100 | 3.919,7 / 1.153,5 | 4.830,1 / 1.567,0 | 24,7 / 78,0 | 102,8 / 295,4 |
| C1 | gRPC | 100 | 1.981,6 / 356,2 | 2.368,6 / 627,9 | 49,1 / 221,4 | 78,7 / 213,1 |
| C2 | REST | 100 | 416,6 / 48,1 | 540,3 / 118,2 | 218,5 / 965,6 | 68,7 / 196,7 |
| C2 | SOAP | 100 | 1.340,3 / 560,3 | 1.947,4 / 1.170,6 | 69,0 / 142,7 | 65,3 / 199,7 |
| C2 | GraphQL | 100 | 703,8 / 138,9 | 918,9 / 235,0 | 130,3 / 587,6 | 75,5 / 207,5 |
| C2 | gRPC | 100 | 374,2 / 8,0 | 542,3 / 47,5 | 221,2 / 1.437,0 | 61,4 / 185,7 |
| C3 | REST | 100 | 285,3 / 22,0 | 451,1 / 68,2 | 291,1 / 1.176,0 | 66,5 / 210,1 |
| C3 | SOAP | 100 | 394,9 / 225,1 | 575,0 / 323,6 | 210,1 / 383,3 | 65,4 / 220,0 |
| C3 | GraphQL | 100 | 1.023,7 / 352,5 | 1.412,1 / 832,9 | 90,4 / 204,9 | 75,8 / 212,0 |
| C3 | gRPC | 100 | 274,4 / 8,8 | 402,7 / 35,6 | 292,9 / 1.571,2 | 65,7 / 206,4 |

- Menor latência média em 36 pares. Java em 35, Python em 1 e 0 empates.
- Maior vazão de sucesso em 36 pares. Java em 35, Python em 0 e 1 empate.
- Maior memória média da API em 36 pares. Java em 36, Python em 0 e 0 empates.

A mediana descreve a chamada típica e P95 descreve a cauda. Compare com sucessos/s quando houver timeouts. Na defesa, leia as duas medidas no mesmo par, depois use bytes e CPU para formular uma hipótese de saturação.

> Em C1, com 100 usuários em SOAP, a mediana foi 10.008,7 / 10.022,7 ms na ordem Python e Java. A vazão de sucesso foi 0,0 / 0,0 respostas por segundo.

Os valores abaixo seguem a ordem Python / Java. O traço indica métrica indisponível. CPU indica percentual de um núcleo.

### REST

Em 9 pares, maior vazão de sucesso em Python em 0 e em Java em 9. Empates em 0.

| Cenário | VUs | Sucessos/s | P50 sucesso ms | P95 sucesso ms | Falhas % | Payload B | CPU API % | Memória API MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | 10 | 67,7 / 175,4 | 91,7 / 5,0 | 166,7 / 9,8 | 0,0 / 0,0 | 124.287,0 / 124.287,0 | 99,1 / 49,6 | 77,2 / 196,3 |
| C1 | 50 | 30,6 / 97,6 | 1.549,6 / 446,6 | 2.472,4 / 750,7 | 0,0 / 0,0 | 124.287,0 / 124.287,0 | 100,5 / 99,0 | 118,8 / 235,0 |
| C1 | 100 | 46,0 / 187,1 | 2.145,6 / 461,9 | 2.656,1 / 669,1 | 0,0 / 0,0 | 124.287,0 / 124.287,0 | 100,1 / 100,3 | 165,8 / 227,8 |
| C2 | 10 | 159,8 / 182,1 | 8,5 / 4,0 | 31,9 / 6,0 | 0,0 / 0,0 | 2.714,4 / 2.714,4 | 54,3 / 21,9 | 61,4 / 185,5 |
| C2 | 50 | 191,8 / 852,3 | 204,7 / 3,5 | 359,3 / 41,0 | 0,0 / 0,0 | 2.714,4 / 2.714,5 | 100,3 / 73,8 | 66,0 / 198,6 |
| C2 | 100 | 218,5 / 965,6 | 416,6 / 48,1 | 540,3 / 118,2 | 0,0 / 0,0 | 2.714,7 / 2.714,5 | 100,3 / 99,3 | 68,7 / 196,7 |
| C3 | 10 | 170,2 / 177,7 | 6,5 / 5,2 | 15,4 / 8,8 | 0,0 / 0,0 | 157,2 / 155,3 | 35,7 / 23,9 | 62,0 / 193,6 |
| C3 | 50 | 267,6 / 785,8 | 140,5 / 8,8 | 223,2 / 42,2 | 0,0 / 0,0 | 158,4 / 156,7 | 100,2 / 58,8 | 64,3 / 208,7 |
| C3 | 100 | 291,1 / 1.176,0 | 285,3 / 22,0 | 451,1 / 68,2 | 0,0 / 0,0 | 158,0 / 156,8 | 100,8 / 85,0 | 66,5 / 210,1 |

### SOAP

Em 9 pares, maior vazão de sucesso em Python em 0 e em Java em 8. Empates em 1.

| Cenário | VUs | Sucessos/s | P50 sucesso ms | P95 sucesso ms | Falhas % | Payload B | CPU API % | Memória API MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | 10 | 9,2 / 10,1 | 966,5 / 792,7 | 1.511,8 / 1.267,5 | 0,0 / 0,0 | 232.580,0 / 199.544,0 | 97,8 / 66,3 | 106,2 / 356,5 |
| C1 | 50 | 9,9 / 13,8 | 4.966,7 / 3.103,3 | 6.057,0 / 4.469,7 | 0,0 / 0,0 | 232.580,0 / 199.544,0 | 100,2 / 100,7 | 126,4 / 401,2 |
| C1 | 100 | 0,0 / 0,0 | — / — | — / — | 100,0 / 100,0 | — / — | 100,4 / 104,7 | 130,3 / 383,2 |
| C2 | 10 | 153,3 / 175,3 | 9,4 / 5,2 | 42,9 / 10,3 | 0,0 / 0,0 | 5.108,3 / 4.498,5 | 84,1 / 44,0 | 63,5 / 193,7 |
| C2 | 50 | 128,5 / 304,4 | 328,1 / 119,4 | 468,7 / 221,6 | 0,0 / 0,0 | 5.107,2 / 4.498,3 | 100,2 / 99,4 | 65,1 / 209,3 |
| C2 | 100 | 69,0 / 142,7 | 1.340,0 / 560,3 | 1.929,7 / 1.170,6 | 0,2 / 0,0 | 5.107,2 / 4.499,3 | 100,1 / 98,7 | 65,3 / 199,7 |
| C3 | 10 | 164,9 / 171,8 | 7,0 / 6,9 | 26,3 / 12,1 | 0,0 / 0,0 | 529,2 / 462,2 | 41,8 / 35,4 | 60,5 / 213,1 |
| C3 | 50 | 216,3 / 459,4 | 169,0 / 46,1 | 264,4 / 149,6 | 0,0 / 0,0 | 530,0 / 463,4 | 100,2 / 98,3 | 63,0 / 221,3 |
| C3 | 100 | 210,1 / 383,3 | 394,8 / 225,1 | 573,9 / 323,6 | 0,1 / 0,0 | 529,6 / 463,1 | 100,5 / 100,3 | 65,4 / 220,0 |

### GraphQL

Em 9 pares, maior vazão de sucesso em Python em 0 e em Java em 9. Empates em 0.

| Cenário | VUs | Sucessos/s | P50 sucesso ms | P95 sucesso ms | Falhas % | Payload B | CPU API % | Memória API MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | 10 | 23,9 / 46,6 | 341,1 / 150,1 | 674,8 / 337,4 | 0,0 / 0,0 | 146.310,0 / 125.309,0 | 99,7 / 99,9 | 88,6 / 240,3 |
| C1 | 50 | 22,6 / 75,1 | 2.124,8 / 617,0 | 2.683,6 / 836,3 | 0,0 / 0,0 | 146.310,0 / 125.309,0 | 99,8 / 99,4 | 99,5 / 248,6 |
| C1 | 100 | 24,7 / 78,0 | 3.919,7 / 1.153,5 | 4.830,1 / 1.567,0 | 0,0 / 0,0 | 146.310,0 / 125.309,0 | 100,1 / 99,1 | 102,8 / 295,4 |
| C2 | 10 | 80,2 / 154,2 | 67,6 / 9,0 | 156,0 / 46,7 | 0,0 / 0,0 | 3.145,5 / 2.745,4 | 97,3 / 71,0 | 71,4 / 207,7 |
| C2 | 50 | 131,7 / 507,5 | 318,7 / 47,7 | 463,1 / 144,7 | 0,0 / 0,0 | 3.145,9 / 2.745,4 | 100,3 / 98,9 | 73,5 / 213,1 |
| C2 | 100 | 130,3 / 587,6 | 703,8 / 138,9 | 918,9 / 235,0 | 0,0 / 0,0 | 3.146,4 / 2.745,6 | 100,2 / 100,7 | 75,5 / 207,5 |
| C3 | 10 | 119,6 / 177,9 | 31,9 / 5,2 | 72,5 / 8,8 | 0,0 / 0,0 | 209,1 / 185,3 | 62,8 / 33,1 | 70,2 / 215,0 |
| C3 | 50 | 147,3 / 662,5 | 271,3 / 9,6 | 446,3 / 61,5 | 0,0 / 0,0 | 209,4 / 186,6 | 99,9 / 86,9 | 73,2 / 223,2 |
| C3 | 100 | 90,4 / 204,9 | 1.023,7 / 352,5 | 1.412,1 / 832,9 | 0,0 / 0,0 | 208,9 / 185,1 | 100,5 / 101,4 | 75,8 / 212,0 |

### gRPC

Em 9 pares, maior vazão de sucesso em Python em 0 e em Java em 9. Empates em 0.

| Cenário | VUs | Sucessos/s | P50 sucesso ms | P95 sucesso ms | Falhas % | Payload B | CPU API % | Memória API MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | 10 | 41,4 / 175,7 | 177,6 / 4,9 | 290,4 / 10,1 | 0,0 / 0,0 | 52.766,0 / 52.766,0 | 100,5 / 48,2 | 70,1 / 209,5 |
| C1 | 50 | 49,0 / 224,2 | 959,8 / 160,2 | 1.189,1 / 265,0 | 0,0 / 0,0 | 52.766,0 / 52.766,0 | 100,1 / 99,7 | 78,7 / 219,1 |
| C1 | 100 | 49,1 / 221,4 | 1.981,6 / 356,2 | 2.368,6 / 627,9 | 0,0 / 0,0 | 52.766,0 / 52.766,0 | 99,9 / 100,3 | 78,7 / 213,1 |
| C2 | 10 | 155,3 / 171,0 | 8,2 / 6,1 | 36,5 / 10,9 | 0,0 / 0,0 | 972,9 / 972,9 | 78,9 / 38,9 | 55,6 / 189,5 |
| C2 | 50 | 226,7 / 876,2 | 156,5 / 4,3 | 256,4 / 9,4 | 0,0 / 0,0 | 972,8 / 973,0 | 100,7 / 66,4 | 57,8 / 192,2 |
| C2 | 100 | 221,2 / 1.437,0 | 374,2 / 8,0 | 542,3 / 47,5 | 0,0 / 0,0 | 973,3 / 973,1 | 100,4 / 101,0 | 61,4 / 185,7 |
| C3 | 10 | 174,1 / 178,7 | 5,5 / 4,6 | 12,0 / 8,1 | 0,0 / 0,0 | 80,9 / 78,9 | 32,3 / 17,9 | 55,9 / 190,6 |
| C3 | 50 | 264,9 / 819,2 | 130,6 / 8,4 | 237,6 / 16,4 | 0,0 / 0,0 | 81,5 / 80,4 | 100,5 / 50,1 | 60,6 / 192,0 |
| C3 | 100 | 292,9 / 1.571,2 | 274,4 / 8,8 | 402,7 / 35,6 | 0,0 / 0,0 | 81,4 / 80,6 | 100,7 / 85,2 | 65,7 / 206,4 |

## Grupo B. Tecnologias dentro de cada linguagem

- C1 · Python, 100 VUs, 4/4 tecnologias. Maior vazão de sucesso em gRPC (49,1/s). Menor mediana de sucesso em gRPC (1.981,6 ms).
- C1 · Java, 100 VUs, 4/4 tecnologias. Maior vazão de sucesso em gRPC (221,4/s). Menor mediana de sucesso em gRPC (356,2 ms).
- C2 · Python, 100 VUs, 4/4 tecnologias. Maior vazão de sucesso em gRPC (221,2/s). Menor mediana de sucesso em gRPC (374,2 ms).
- C2 · Java, 100 VUs, 4/4 tecnologias. Maior vazão de sucesso em gRPC (1.437,0/s). Menor mediana de sucesso em gRPC (8,0 ms).
- C3 · Python, 100 VUs, 4/4 tecnologias. Maior vazão de sucesso em gRPC (292,9/s). Menor mediana de sucesso em gRPC (274,4 ms).
- C3 · Java, 100 VUs, 4/4 tecnologias. Maior vazão de sucesso em gRPC (1.571,2/s). Menor mediana de sucesso em gRPC (8,8 ms).

- C1 · SOAP Python. 10 VUs: p95 1.511,8 ms, 9,2 sucessos/s; 50 VUs: p95 6.057,0 ms, 9,9 sucessos/s; 100 VUs: p95 10.024,8 ms, 0,0 sucessos/s.
- C1 · SOAP Java. 10 VUs: p95 1.267,5 ms, 10,1 sucessos/s; 50 VUs: p95 4.469,7 ms, 13,8 sucessos/s; 100 VUs: p95 10.038,8 ms, 0,0 sucessos/s.
- C1 · GraphQL Python. 10 VUs: p95 674,8 ms, 23,9 sucessos/s; 50 VUs: p95 2.683,6 ms, 22,6 sucessos/s; 100 VUs: p95 4.830,1 ms, 24,7 sucessos/s.
- C1 · GraphQL Java. 10 VUs: p95 337,4 ms, 46,6 sucessos/s; 50 VUs: p95 836,3 ms, 75,1 sucessos/s; 100 VUs: p95 1.567,0 ms, 78,0 sucessos/s.
- C3 · REST Python. 10 VUs: p95 15,4 ms, 170,2 sucessos/s; 50 VUs: p95 223,2 ms, 267,6 sucessos/s; 100 VUs: p95 451,1 ms, 291,1 sucessos/s.
- C3 · REST Java. 10 VUs: p95 8,8 ms, 177,7 sucessos/s; 50 VUs: p95 42,2 ms, 785,8 sucessos/s; 100 VUs: p95 68,2 ms, 1.176,0 sucessos/s.
- C2 · gRPC Python. 10 VUs: p95 36,5 ms, 155,3 sucessos/s; 50 VUs: p95 256,4 ms, 226,7 sucessos/s; 100 VUs: p95 542,3 ms, 221,2 sucessos/s.
- C2 · gRPC Java. 10 VUs: p95 10,9 ms, 171,0 sucessos/s; 50 VUs: p95 9,4 ms, 876,2 sucessos/s; 100 VUs: p95 47,5 ms, 1.437,0 sucessos/s.

- **C1.** REST Java teve a maior variação relativa de vazão útil de 50 a 100 VUs (91,8%). Passou de 97,6 a 187,1 sucessos/s e de 750,7 a 669,1 ms no P95 de tentativas.
- **C2.** gRPC Java teve a maior variação relativa de vazão útil de 50 a 100 VUs (64,0%). Passou de 876,2 a 1.437,0 sucessos/s e de 9,4 a 47,5 ms no P95 de tentativas.
- **C3.** gRPC Java teve a maior variação relativa de vazão útil de 50 a 100 VUs (91,8%). Passou de 819,2 a 1.571,2 sucessos/s e de 16,4 a 35,6 ms no P95 de tentativas.

- Python C3 · 143.458 inserções em 12 rodadas, com 143.448 sucessos informados pelo cliente no aquecimento e na medição.
- Java C3 · 354.077 inserções em 12 rodadas, com 354.077 sucessos informados pelo cliente no aquecimento e na medição.

As sequências seguem a carga crescente. Se a vazão perde ganho de 50 para 100 usuários, P95 e CPU mostram se a mesma pilha acumulou espera. Uma queda nos sucessos acompanhada de falhas mostra pressão sobre a capacidade útil. Leia a CPU do banco na mesma linha.

| Cenário | Pilha | VUs | Sucessos/s | P95 tentativas ms | CPU API % | CPU banco % | Falhas % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | REST Python | 10 → 50 → 100 | 67,7 → 30,6 → 46,0 | 166,7 → 2.472,4 → 2.656,1 | 99,1 → 100,5 → 100,1 | 7,4 → 5,4 → 6,2 | 0,0 → 0,0 → 0,0 |
| C1 | REST Java | 10 → 50 → 100 | 175,4 → 97,6 → 187,1 | 9,8 → 750,7 → 669,1 | 49,6 → 99,0 → 100,3 | 16,0 → 18,9 → 21,8 | 0,0 → 0,0 → 0,0 |
| C1 | SOAP Python | 10 → 50 → 100 | 9,2 → 9,9 → 0,0 | 1.511,8 → 6.057,0 → 10.024,8 | 97,8 → 100,2 → 100,4 | 6,2 → 5,2 → 1,1 | 0,0 → 0,0 → 100,0 |
| C1 | SOAP Java | 10 → 50 → 100 | 10,1 → 13,8 → 0,0 | 1.267,5 → 4.469,7 → 10.038,8 | 66,3 → 100,7 → 104,7 | 1,6 → 3,1 → 9,4 | 0,0 → 0,0 → 100,0 |
| C1 | GraphQL Python | 10 → 50 → 100 | 23,9 → 22,6 → 24,7 | 674,8 → 2.683,6 → 4.830,1 | 99,7 → 99,8 → 100,1 | 2,8 → 5,2 → 4,1 | 0,0 → 0,0 → 0,0 |
| C1 | GraphQL Java | 10 → 50 → 100 | 46,6 → 75,1 → 78,0 | 337,4 → 836,3 → 1.567,0 | 99,9 → 99,4 → 99,1 | 11,2 → 13,5 → 10,4 | 0,0 → 0,0 → 0,0 |
| C1 | gRPC Python | 10 → 50 → 100 | 41,4 → 49,0 → 49,1 | 290,4 → 1.189,1 → 2.368,6 | 100,5 → 100,1 → 99,9 | 8,0 → 8,0 → 8,3 | 0,0 → 0,0 → 0,0 |
| C1 | gRPC Java | 10 → 50 → 100 | 175,7 → 224,2 → 221,4 | 10,1 → 265,0 → 627,9 | 48,2 → 99,7 → 100,3 | 21,6 → 23,2 → 22,3 | 0,0 → 0,0 → 0,0 |
| C2 | REST Python | 10 → 50 → 100 | 159,8 → 191,8 → 218,5 | 31,9 → 359,3 → 540,3 | 54,3 → 100,3 → 100,3 | 7,4 → 14,1 → 12,3 | 0,0 → 0,0 → 0,0 |
| C2 | REST Java | 10 → 50 → 100 | 182,1 → 852,3 → 965,6 | 6,0 → 41,0 → 118,2 | 21,9 → 73,8 → 99,3 | 11,4 → 50,2 → 56,0 | 0,0 → 0,0 → 0,0 |
| C2 | SOAP Python | 10 → 50 → 100 | 153,3 → 128,5 → 69,0 | 42,9 → 468,7 → 1.947,4 | 84,1 → 100,2 → 100,1 | 8,6 → 6,9 → 11,4 | 0,0 → 0,0 → 0,2 |
| C2 | SOAP Java | 10 → 50 → 100 | 175,3 → 304,4 → 142,7 | 10,3 → 221,6 → 1.170,6 | 44,0 → 99,4 → 98,7 | 10,0 → 22,6 → 17,1 | 0,0 → 0,0 → 0,0 |
| C2 | GraphQL Python | 10 → 50 → 100 | 80,2 → 131,7 → 130,3 | 156,0 → 463,1 → 918,9 | 97,3 → 100,3 → 100,2 | 13,5 → 10,8 → 10,1 | 0,0 → 0,0 → 0,0 |
| C2 | GraphQL Java | 10 → 50 → 100 | 154,2 → 507,5 → 587,6 | 46,7 → 144,7 → 235,0 | 71,0 → 98,9 → 100,7 | 19,6 → 28,2 → 33,8 | 0,0 → 0,0 → 0,0 |
| C2 | gRPC Python | 10 → 50 → 100 | 155,3 → 226,7 → 221,2 | 36,5 → 256,4 → 542,3 | 78,9 → 100,7 → 100,4 | 15,2 → 15,4 → 10,3 | 0,0 → 0,0 → 0,0 |
| C2 | gRPC Java | 10 → 50 → 100 | 171,0 → 876,2 → 1.437,0 | 10,9 → 9,4 → 47,5 | 38,9 → 66,4 → 101,0 | 22,3 → 48,2 → 89,5 | 0,0 → 0,0 → 0,0 |
| C3 | REST Python | 10 → 50 → 100 | 170,2 → 267,6 → 291,1 | 15,4 → 223,2 → 451,1 | 35,7 → 100,2 → 100,8 | 9,3 → 14,3 → 13,1 | 0,0 → 0,0 → 0,0 |
| C3 | REST Java | 10 → 50 → 100 | 177,7 → 785,8 → 1.176,0 | 8,8 → 42,2 → 68,2 | 23,9 → 58,8 → 85,0 | 6,8 → 36,2 → 48,2 | 0,0 → 0,0 → 0,0 |
| C3 | SOAP Python | 10 → 50 → 100 | 164,9 → 216,3 → 210,1 | 26,3 → 264,4 → 575,0 | 41,8 → 100,2 → 100,5 | 7,4 → 11,4 → 11,2 | 0,0 → 0,0 → 0,1 |
| C3 | SOAP Java | 10 → 50 → 100 | 171,8 → 459,4 → 383,3 | 12,1 → 149,6 → 323,6 | 35,4 → 98,3 → 100,3 | 7,2 → 23,1 → 21,3 | 0,0 → 0,0 → 0,0 |
| C3 | GraphQL Python | 10 → 50 → 100 | 119,6 → 147,3 → 90,4 | 72,5 → 446,3 → 1.412,1 | 62,8 → 99,9 → 100,5 | 9,5 → 10,0 → 9,6 | 0,0 → 0,0 → 0,0 |
| C3 | GraphQL Java | 10 → 50 → 100 | 177,9 → 662,5 → 204,9 | 8,8 → 61,5 → 832,9 | 33,1 → 86,9 → 101,4 | 7,7 → 32,5 → 25,3 | 0,0 → 0,0 → 0,0 |
| C3 | gRPC Python | 10 → 50 → 100 | 174,1 → 264,9 → 292,9 | 12,0 → 237,6 → 402,7 | 32,3 → 100,5 → 100,7 | 10,0 → 14,8 → 12,6 | 0,0 → 0,0 → 0,0 |
| C3 | gRPC Java | 10 → 50 → 100 | 178,7 → 819,2 → 1.571,2 | 8,1 → 16,4 → 35,6 | 17,9 → 50,1 → 85,2 | 8,7 → 39,6 → 70,2 | 0,0 → 0,0 → 0,0 |

Na defesa, cite a carga e quantos protocolos entraram na comparação. Em C3 a operação inclui validação e escrita. Em C2 o banco filtra e ordena uma relação, e GraphQL executa a mesma projeção nas duas pilhas.

> C1 · Python, 100 VUs, 4/4 tecnologias. Maior vazão de sucesso em gRPC (49,1/s). Menor mediana de sucesso em gRPC (1.981,6 ms).

## Grupo C. Recursos, payload e visão geral

| Cenário | VUs | Mais sucessos/s | Menor P50 de sucesso | Mais CPU API | Mais memória API | Menor corpo com sucesso | Mais falhas (n) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | 10 | gRPC Java · 175,7/s | gRPC Java · 4,9 ms | gRPC Python · 100,5% | SOAP Java · 356,5 MiB | gRPC Python, gRPC Java · 52.766,0 B | todas as pilhas · 0,0 |
| C1 | 50 | gRPC Java · 224,2/s | gRPC Java · 160,2 ms | SOAP Java · 100,7% | SOAP Java · 401,2 MiB | gRPC Python, gRPC Java · 52.766,0 B | todas as pilhas · 0,0 |
| C1 | 100 | gRPC Java · 221,4/s | gRPC Java · 356,2 ms | SOAP Java · 104,7% | SOAP Java · 383,2 MiB | gRPC Java, gRPC Python · 52.766,0 B | SOAP Python · 415,0 |
| C2 | 10 | REST Java · 182,1/s | REST Java · 4,0 ms | GraphQL Python · 97,3% | GraphQL Java · 207,7 MiB | gRPC Java · 972,9 B | todas as pilhas · 0,0 |
| C2 | 50 | gRPC Java · 876,2/s | REST Java · 3,5 ms | gRPC Python · 100,7% | GraphQL Java · 213,1 MiB | gRPC Python · 972,8 B | todas as pilhas · 0,0 |
| C2 | 100 | gRPC Java · 1.437,0/s | gRPC Java · 8,0 ms | gRPC Java · 101,0% | GraphQL Java · 207,5 MiB | gRPC Java · 973,1 B | SOAP Python · 6,0 |
| C3 | 10 | gRPC Java · 178,7/s | gRPC Java · 4,6 ms | GraphQL Python · 62,8% | GraphQL Java · 215,0 MiB | gRPC Java · 78,9 B | todas as pilhas · 0,0 |
| C3 | 50 | gRPC Java · 819,2/s | gRPC Java · 8,4 ms | gRPC Python · 100,5% | GraphQL Java · 223,2 MiB | gRPC Java · 80,4 B | todas as pilhas · 0,0 |
| C3 | 100 | gRPC Java · 1.571,2/s | gRPC Java · 8,8 ms | GraphQL Java · 101,4% | SOAP Java · 220,0 MiB | gRPC Java · 80,6 B | SOAP Python · 6,0 |

Maior CPU média da API observada. SOAP Java · C1 / 100 VUs · 104,7% de um núcleo. Maior CPU média do banco. gRPC Java · C2 / 100 VUs · 89,5% de um núcleo. CPU de contêiner externo sem amostras na janela.

Memória mediana entre rodadas por linguagem. Python 69,4 MiB, Java 209,8 MiB. O tamanho inclui o corpo HTTP ou a mensagem gRPC serializada. Compare conteúdo, vazão e orçamento de CPU antes de atribuir a diferença ao tamanho.

- Python C1 a 100 VUs · GraphQL 146.310 B, REST 124.287 B, gRPC 52.766 B.
- Java C1 a 100 VUs · GraphQL 125.309 B, REST 124.287 B, gRPC 52.766 B.

Prontidão mediana por linguagem. Python 2,57 s, Java 8,08 s. Inclui a detecção pelo healthcheck. As janelas de aquecimento de cinco segundos e o log Serial GC são evidência temporal. O desenho inclui rampa, pool, JIT e caches. A medição oficial começa após 15 s de aquecimento.

Medianas das latências médias de cada janela de aquecimento, agrupadas por linguagem. A composição de cargas e cenários influencia a série.

- Java · desde 0 s: 261,7 ms, desde 5 s: 160,4 ms, desde 10 s: 99,2 ms
- Python · desde 0 s: 214,9 ms, desde 5 s: 330,5 ms, desde 10 s: 300,7 ms

Variação da mediana de latência das respostas bem-sucedidas entre os primeiros e os últimos 15 s da janela oficial. Cada valor agrega a variação mediana por cenário e linguagem.

- Java C1 · -20,0% de variação em 11 rodadas comparáveis.
- Java C2 · -21,9% de variação em 12 rodadas comparáveis.
- Java C3 · -19,2% de variação em 12 rodadas comparáveis.
- Python C1 · 10,2% de variação em 11 rodadas comparáveis.
- Python C2 · 6,3% de variação em 12 rodadas comparáveis.
- Python C3 · -0,4% de variação em 12 rodadas comparáveis.

Na defesa, aponte qual camada se aproximou do limite observado. Recursos do banco e da API sustentam hipóteses sobre onde há espera. Tempo de aquisição, fila Tomcat e tempo SQL por consulta exigiriam instrumentação própria.

> A maior média de CPU do banco ocorreu em gRPC Java · C2 / 100 VUs · 89,5% de um núcleo. Cruzei esse valor com CPU da API, volume de resposta e vazão para investigar o gargalo.

### Leitura dos gráficos

As figuras usam cor por tecnologia, linha contínua para Python e tracejada para Java. [Oito pilhas](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/charts/geral) · [Python](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/charts/python) · [Java](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/charts/java) · [REST](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/charts/protocolo-rest) · [SOAP](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/charts/protocolo-soap) · [GraphQL](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/charts/protocolo-graphql) · [gRPC](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/charts/protocolo-grpc)

- **Média, mediana, P95 e P99.** O tempo vai do início da chamada até o retorno do cliente de protocolo, incluindo decodificação e falhas. A validação semântica posterior determina o sucesso. Nos gráficos condicionados a sucesso, o ponto de SOAP C1 a 100 VUs fica vazio. A escala logarítmica conserva a cauda e permite ler as curvas mais rápidas. Na defesa, explique o grupo de amostras antes de comparar percentis.

- **Vazão total, de sucesso e taxa de falhas.** Divida as contagens por 45 s. Uma vazão total positiva com vazão de sucesso zero indica tentativas frustradas. A mesma espera de 50 ms por VU e o modelo de carga fechado fazem com que latência maior também reduza quantas solicitações cada usuário consegue iniciar.

- **Payload.** Em HTTP mede-se o corpo recebido pela biblioteca. Em gRPC, a mensagem Protobuf serializada. C1 e C2 têm listas com 1.000 e 20 registros, respectivamente. Em C3, nomes, e-mails e IDs podem variar. Na defesa, compare a mesma operação e declare a exclusão de cabeçalhos, framing e respostas malsucedidas.

- **CPU e memória.** As médias e picos vêm de amostras do Docker na janela, em percentuais de um núcleo e MiB. Quotas por contêiner, coleta amostral e escalonamento explicam por que leituras pontuais podem ultrapassar 100%. A CPU do PostgreSQL e do Locust ajuda a avaliar a plausibilidade de contenção. A memória do contêiner Java inclui heap e componentes nativos, e a de Python inclui o interpretador e as bibliotecas.

- **Prontidão e aquecimento.** A prontidão inclui o healthcheck. Os logs e as janelas de aquecimento ajudam a localizar mudanças temporais. Na defesa, informe que o desenho deixou JIT, abertura de conexões, cache e GC coexistirem.

## SOAP C1 com 100 usuários

| Cenário | VUs | Pilha | Tentativas | Sucessos | Falhas | Falhas % | Tipo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | 100 | SOAP Java | 400 | 0 | 400 | 100,000 | ReadTimeout (400) |
| C1 | 100 | SOAP Python | 415 | 0 | 415 | 100,000 | ReadTimeout (415) |
| C2 | 100 | SOAP Python | 3111 | 3105 | 6 | 0,193 | ReadTimeout (6) |
| C3 | 100 | SOAP Python | 9462 | 9456 | 6 | 0,063 | ReadTimeout (6) |

**Fato medido.** A campanha mede timeouts no cliente com limite de leitura de 10 s. Em C1, a listagem contém os 1.000 usuários da massa principal. Os valores de latência da rodada com zero sucessos são tempos de falha.

- Histórico Python · C1 / 100 VUs · 430 tentativas, 391 timeouts, 39 sucessos, 90,93% de falhas, 100,47% de CPU e fila Waitress de até 82 tarefas.
- Python atual · C1 / 100 VUs · 415 tentativas, 415 falhas (100,00%), p50 das tentativas 10.008,7 ms, p95 10.024,8 ms, 0,0 sucessos/s, 100,4% de CPU e 130,3 MiB na API. Latência de sucesso e tamanho de corpo de sucesso indisponíveis. Falhas por tipo · 415 ReadTimeout.
- Java atual · C1 / 100 VUs · 400 tentativas, 400 falhas (100,00%), p50 das tentativas 10.022,7 ms, p95 10.038,8 ms, 0,0 sucessos/s, 104,7% de CPU e 383,2 MiB na API. Latência de sucesso e tamanho de corpo de sucesso indisponíveis. Falhas por tipo · 400 ReadTimeout.
- Python · API 100,43%, banco 1,14%, Locust 4,71% de um núcleo. P95 das falhas 10.024,8 ms. Log Waitress com fila de até 83 tarefas durante a rodada.
- Java · API 104,73%, banco 9,36%, Locust 2,05% de um núcleo. P95 das falhas 10.038,8 ms. 97 pausas Serial GC com timestamp na janela, 19,39 s somados.

| Linguagem | VUs | Sucessos/s | Payload B | CPU API % | Memória API MiB | Maior fila Waitress (log) | Soma de pausas Java (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Java | 10 | 10,1 | 199.544 | 66,31 | 356,5 | — | 17,87 |
| Python | 10 | 9,2 | 232.580 | 97,80 | 106,2 | — | — |
| Java | 50 | 13,8 | 199.544 | 100,74 | 401,2 | — | 23,30 |
| Python | 50 | 9,9 | 232.580 | 100,23 | 126,4 | 35 | — |
| Java | 100 | 0,0 | — | 104,73 | 383,2 | — | 19,39 |
| Python | 100 | 0,0 | — | 100,43 | 130,3 | 83 | — |

Pilotos de aceitação com janela de oito segundos e a mesma massa. Java · 5 VUs · 80 sucessos e 199.544 B de corpo médio de sucesso. Python · 5 VUs · 63 sucessos e 232.580 B de corpo médio de sucesso.

**Inferência.** A atividade próxima à quota da API e a fila observada no Waitress apontam para pressão no caminho de atendimento. O PostgreSQL e o gerador exibiram CPU bem abaixo das APIs nessas duas rodadas. As duas pilhas deixaram todas as tentativas vencerem no cliente a 100 VUs. Trocar o servidor e o runtime manteve a operação ampla, o contrato, a cota, a concorrência, o cliente Zeep e o timeout.

**Hipóteses.** Fila diante dos 16 workers, materialização da lista, serialização XML, retenção de objetos e pausas de GC podem ampliar a latência no servidor. Desserialização XML pelo Zeep ocupa tempo do cliente nas respostas que chegam. O erro ReadTimeout indica espera de leitura no transporte, sem evidência de que o parser tenha processado um corpo completo para essas tentativas. Espera por pool ou SQL também é possível mesmo com baixa CPU do banco.

**Limitações.** O experimento não instrumentou CPU por thread, fila Tomcat, espera de pool, tempo SQL, serialização, parsing ou JIT isoladamente. A soma de pausas do GC descreve a janela Java. A quantidade de timeouts depende também de rampa, duração e drenagem. Cada célula teve uma rodada.

> Com 100 usuários, SOAP C1 teve zero respostas validadas nas duas pilhas. A evidência de maior pressão na API vem da CPU, da fila do Waitress e dos logs de GC da JVM. A causa exata exigiria instrumentação adicional.

[Timeout de leitura no Requests](https://requests.readthedocs.io/en/latest/user/advanced/#timeouts) · [Métricas do Docker](https://docs.docker.com/reference/cli/docker/container/stats/) · [Serial GC no JDK 21](https://docs.oracle.com/en/java/javase/21/gctuning/available-collectors.html)

## Alcance

O experimento mede pilhas completas em um host Windows/WSL2, com um processo ativo por rodada. Uma execução por célula deixa incerteza entre rodadas. O histórico Python foi medido antes da correção de concorrência. A comparação pareada usa os dados da campanha indicada acima. Os recursos Docker representam cotas, com possíveis efeitos de escalonamento do host.
