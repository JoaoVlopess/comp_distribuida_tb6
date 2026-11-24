from random import Random

from app.contract import BY_NAME
from benchmark.clients import normalize_item, wire_items

SCENARIOS = {
    "C1": BY_NAME["listar_usuarios"],
    "C2": BY_NAME["listar_musicas_playlist"],
    "C3": BY_NAME["criar_usuario"],
}


class Workload:
    def __init__(self, scenario, initial, round_id, user_number):
        self.operation = SCENARIOS[scenario]
        self.scenario = scenario
        self.initial = initial
        self.round_id = round_id
        self.user_number = user_number
        self.rng = Random(602026 + user_number)
        self.sequence = 0

    def arguments(self):
        self.sequence += 1
        if self.scenario == "C1":
            return None, None
        if self.scenario == "C2":
            low, high = self.initial["id_ranges"]["playlists"]
            return self.rng.randint(low, high), None
        email = f"b-{self.round_id}-{self.user_number}-{self.sequence}@example.com"
        return None, {"nome": "Usuário de carga", "idade": 32, "email": email, "ativo": False}

    def validate(self, protocol, wire, inputs):
        if self.scenario == "C3":
            user = normalize_item(protocol, self.operation.resource, wire)
            if user["id"] <= self.initial["counts"]["usuarios"] or not user["criado_em"]:
                raise ValueError("Identidade ou timestamp de escrita inválido")
            if any(user[key] != value for key, value in inputs.items()):
                raise ValueError("Resposta de escrita divergiu da entrada")
            return
        items = wire_items(protocol, wire)
        expected = (self.initial["counts"]["usuarios"] if self.scenario == "C1"
                    else self.initial["links_per_playlist"])
        if len(items) != expected:
            raise ValueError(f"Cardinalidade {len(items)} difere de {expected}")
        first = normalize_item(protocol, self.operation.resource, items[0])
        last = normalize_item(protocol, self.operation.resource, items[-1])
        if self.scenario == "C1" and (first["id"], last["id"]) != (1, expected):
            raise ValueError("IDs extremos da lista diferem do seed")
        if self.scenario == "C2" and (first["id"] <= 0 or last["id"] <= 0):
            raise ValueError("IDs de músicas inválidos")
