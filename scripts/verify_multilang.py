"""Gera a matriz funcional a partir da suíte de rede efetivamente executada."""
import argparse
import csv
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from benchmark.targets import LANGUAGES, PYTHON_PORTS

EXPECTED_CASES = {
    1: "Usuário criado, normalizado e persistido",
    2: "Usuários completos em ordem de ID",
    3: "Usuário conhecido consultado por ID",
    4: "Campos alterados e demais campos preservados",
    5: "Usuário removido e consulta posterior inexistente",
    6: "Música criada com os atributos fornecidos",
    7: "Músicas completas em ordem de ID",
    8: "Música conhecida consultada por ID",
    9: "Campos da música atualizados e persistidos",
    10: "Música removida e consulta posterior inexistente",
    11: "Playlist criada com vínculos na ordem recebida",
    12: "Playlists e vínculos em ordem",
    13: "Playlist consultada com seus vínculos",
    14: "Troca ordenada e atômica de vínculos",
    15: "Playlist e vínculos removidos em cascata",
    16: "Playlists do proprietário filtradas por ID",
    17: "Músicas da playlist ordenadas por posição",
    18: "Playlists da música filtradas por associação",
    19: "ID BIGINT inexistente retorna NOT_FOUND",
    20: "Criar playlist vazia retorna INVALID_ARGUMENT",
    21: "Proprietário inexistente retorna NOT_FOUND",
    22: "Remover proprietário vinculado retorna FAILED_PRECONDITION",
    23: "Remover música vinculada retorna FAILED_PRECONDITION",
    24: "E-mail duplicado retorna ALREADY_EXISTS",
    25: "Tipo, tamanho e campos obrigatórios são validados",
    26: "ID não positivo retorna INVALID_ARGUMENT",
    27: "Vínculo duplicado retorna INVALID_ARGUMENT",
    28: "Atualização para lista vazia rejeitada, estado preservado",
    29: "Null explícito limpa campo e patch vazio é rejeitado",
    30: "False e timestamp preservados, proprietário imutável",
    31: "Referência inválida provoca rollback integral",
}
CASE = re.compile(r"test_F(\d{2})_(.+)\[(python|java)-(rest|soap|graphql|grpc)\]")


def outcome(testcase):
    return next((child.tag for child in testcase if child.tag in {"failure", "error", "skipped"}), "aprovado")


def matrix(report):
    root = ET.parse(report)
    rows = {}
    for testcase in root.iter("testcase"):
        match = CASE.fullmatch(testcase.attrib["name"])
        if match is None:
            continue
        number, operation, language, protocol = match.groups()
        number = int(number)
        if (language, protocol, number) in rows:
            raise ValueError(f"Caso duplicado no JUnit: {match.group(0)}")
        result = outcome(testcase)
        rows[language, protocol, number] = {
            "language": language, "technology": protocol, "case": f"F{number:02}",
            "operation": operation, "expected": EXPECTED_CASES[number], "observed": result,
        }
    for language in LANGUAGES:
        for protocol in PYTHON_PORTS:
            for number, expected in EXPECTED_CASES.items():
                rows.setdefault((language, protocol, number), {
                    "language": language, "technology": protocol, "case": f"F{number:02}",
                    "operation": "", "expected": expected, "observed": "ausente",
                })
    return [rows[key] for key in sorted(rows)]


def verify(report, java_report):
    rows = matrix(report)
    if len(rows) != 248 or any(row["observed"] != "aprovado" for row in rows):
        raise ValueError("A campanha exige F01–F31 aprovados nas oito interfaces")
    required = {"test_interoperabilidade_e_respostas_equivalentes",
                "test_edicao_concorrente_da_playlist_entre_linguagens",
                "test_unicidade_concorrente_entre_linguagens",
                "test_normalizacao_internacional_entre_linguagens"}
    for case in ET.parse(report).iter("testcase"):
        if case.attrib["name"] in required and outcome(case) == "aprovado":
            required.remove(case.attrib["name"])
    if required:
        raise ValueError("Faltam testes aprovados de interoperabilidade/concorrência")
    snapshot = list(ET.parse(java_report).iter("testcase"))
    if len(snapshot) != 2 or any(outcome(case) != "aprovado" or not case.attrib["name"].startswith(
            "preservesSnapshotAfterConcurrentDelete") for case in snapshot):
        raise ValueError("Faltam as duas regressões JDBC aprovadas com PostgreSQL")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = matrix(args.report)
    with args.output.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    if any(row["observed"] != "aprovado" for row in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
