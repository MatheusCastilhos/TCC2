import json
import random
from pathlib import Path


PASTA_CATALOGOS = Path(__file__).resolve().parent / "catalogos"
MAX_ANTECEDENTES_ADICIONAIS = 2

FAIXAS_ETARIAS = {
    "varizes_sintomaticas": (18, 85),
    "daop_claudicacao_intermitente": (50, 85),
    "tvp_aguda_unilateral": (18, 85),
    "ulcera_pe_diabetes_daop": (50, 85),
    "estenose_carotidea_amaurose_fugaz": (55, 85),
}

IDADE_MINIMA_APOSENTADORIA = 60
IDADE_MINIMA_ESCOLARIDADE = {
    "ensino superior completo": 21,
    "pós-graduação completa": 23,
}

TRABALHO_REMUNERADO = "exerce atividade remunerada"
APOSENTADO = "está aposentado e não exerce atividade remunerada"
SEM_RENDA = "sem renda pessoal"


def carregar_catalogo(nome_arquivo):
    caminho = PASTA_CATALOGOS / nome_arquivo
    with caminho.open(encoding="utf-8") as arquivo:
        return json.load(arquivo)


def sortear_campos(opcoes, *, manter_desconhecidos=False):
    campos = {}

    for nome, valores in opcoes.items():
        valor = random.choice(valores)
        if valor is not None or manter_desconhecidos:
            campos[nome] = valor

    return campos


def sortear_identidade(id_diagnostico, catalogo):
    sexo = random.choice(["masculino", "feminino"])
    chave = "prenomes_masculinos" if sexo == "masculino" else "prenomes_femininos"
    idade_minima, idade_maxima = FAIXAS_ETARIAS[id_diagnostico]

    return {
        "nome": random.choice(catalogo[chave]).capitalize(),
        "sobrenome": random.choice(catalogo["sobrenomes"]).capitalize(),
        "idade": random.randint(idade_minima, idade_maxima),
        "sexo": sexo,
    }


def sortear_manifestacoes(diagnostico, regra):
    disponiveis = diagnostico["manifestacoes"]
    quantidade = random.randint(regra["quantidade_minima"], len(disponiveis))

    if regra["com_reposicao"]:
        selecionadas = random.choices(disponiveis, k=quantidade)
    else:
        selecionadas = random.sample(disponiveis, k=quantidade)

    manifestacoes = []
    for item in selecionadas:
        detalhes = dict(item.get("fixos", {}))
        detalhes.update(sortear_campos(item.get("opcoes", {})))

        manifestacoes.append({
            "id": item["id"],
            "categoria": item["categoria"],
            "tipo": item["tipo"],
            "detalhes": detalhes,
        })

    return manifestacoes


def sortear_secao(estados, opcoes, *, obrigatorios=(), max_adicionais=1):
    """Sorteia o estado da seção e, quando relatada, seus itens."""
    estado = "relatado" if obrigatorios else random.choice(estados)
    secao = {"estado": estado}

    if estado == "relatado":
        minimo = 0 if obrigatorios else 1
        limite = min(max_adicionais, len(opcoes))
        quantidade = random.randint(minimo, limite)
        secao["itens"] = list(obrigatorios) + random.sample(opcoes, quantidade)

    return secao


def sortear_doencas(diagnostico, catalogo, estados):
    disponiveis = {
        item["condicao"]: {
            "id": item["id"],
            "condicao": item["condicao"],
            "tipo": item["tipo"],
        }
        for item in catalogo["antecedentes"]
    }

    obrigatorios = []
    for exigido in diagnostico.get("antecedentes_pessoais", {}).get("doencas", []):
        dados = disponiveis.pop(exigido["condicao"])
        obrigatorios.append({**dados, **exigido})

    doencas = sortear_secao(
        estados,
        list(disponiveis.values()),
        obrigatorios=obrigatorios,
        max_adicionais=MAX_ANTECEDENTES_ADICIONAIS,
    )

    for item in doencas.get("itens", []):
        tempos = catalogo["tempos_dos_antecedentes"][item["tipo"]]
        item.update(sortear_campos(tempos, manter_desconhecidos=True))

    return doencas


def sortear_antecedentes(diagnostico, catalogo):
    estados = list(catalogo["estados_do_relato"])
    tempos = catalogo["tempos_de_cirurgias_e_internacoes"]
    doencas = sortear_doencas(diagnostico, catalogo, estados)

    cirurgias = sortear_secao(estados, catalogo["cirurgias"])
    internacoes_cirurgicas = []

    if cirurgias["estado"] == "relatado":
        registros = []
        for item in cirurgias["itens"]:
            quando = sortear_campos(tempos, manter_desconhecidos=True)
            registros.append({**item, **quando})

            if item["houve_internacao"]:
                internacoes_cirurgicas.append({
                    "cirurgia_id": item["id"],
                    "motivo": item["procedimento"],
                    **quando,
                })

        cirurgias["itens"] = registros

    internacoes = sortear_secao(
        estados,
        catalogo["internacoes_clinicas"],
        obrigatorios=internacoes_cirurgicas,
    )

    if internacoes["estado"] == "relatado":
        registros = []
        for item in internacoes["itens"]:
            if "cirurgia_id" in item:
                registros.append(item)
            else:
                quando = sortear_campos(tempos, manter_desconhecidos=True)
                registros.append({**item, **quando})
        internacoes["itens"] = registros

    alergias = sortear_secao(estados, catalogo["alergias"])
    if alergias["estado"] == "relatado":
        registros = []
        for item in alergias["itens"]:
            detalhes = sortear_campos(item["opcoes"], manter_desconhecidos=True)
            registros.append({
                "substancia": item["substancia"],
                **detalhes,
            })
        alergias["itens"] = registros

    return {
        "doencas": doencas,
        "cirurgias": cirurgias,
        "internacoes": internacoes,
        "alergias": alergias,
    }


def sortear_historico_familiar(catalogo):
    opcoes = catalogo["antecedentes_familiares"]
    estados = list(catalogo["estados_do_relato"])
    familiar = sortear_secao(estados, opcoes["condicoes"])

    if familiar["estado"] == "relatado":
        registros = []
        for item in familiar["itens"]:
            if item["tipo"] == "evento":
                campo_idade = "idade_do_familiar_no_evento"
            else:
                campo_idade = "idade_do_familiar_no_diagnostico"

            registros.append({
                "parentesco": random.choice(opcoes["parentescos"]),
                "condicao": item["condicao"],
                campo_idade: random.choice(
                    opcoes["idades_do_familiar_no_diagnostico_ou_evento"]
                ),
            })
        familiar["itens"] = registros

    return familiar

def sortear_medicamentos(catalogo, antecedentes_pessoais, identidade):
    doencas = antecedentes_pessoais["doencas"].get("itens", [])
    ids_doencas = {doenca["id"] for doenca in doencas}
    elegiveis = []

    for medicamento in catalogo["medicamentos"]:
        antecedente = medicamento.get("requer_antecedente")
        if antecedente is not None and antecedente not in ids_doencas:
            continue

        # Recorte sintético de elegibilidade para o piloto.
        if medicamento["id"] == "anticoncepcional_oral":
            if identidade["sexo"] != "feminino" or not 18 <= identidade["idade"] <= 49:
                continue

        elegiveis.append(medicamento)

    estados = list(catalogo["estados_uso_atual"])

    if not elegiveis:
        estados.remove("relatado")

    estado = random.choice(estados)
    resultado = {"estado": estado}

    if estado == "relatado":
        quantidade = random.randint(1, len(elegiveis))
        resultado["itens"] = []

        for medicamento in random.sample(elegiveis, k=quantidade):
            relato = {
                "finalidade_relatada": medicamento["finalidade_relatada"]
            }

            if "nome" in medicamento:
                lembra_nome = random.choice([True, False])
                relato["nome"] = medicamento["nome"] if lembra_nome else None

            if "classe_relatada" in medicamento:
                relato["classe_relatada"] = medicamento["classe_relatada"]

            resultado["itens"].append(relato)

    return resultado

def sortear_habitos(catalogo):
    habitos = []

    for item in catalogo["habitos"]:
        habito = {"tipo": item["id"], "nome": item["nome"]}
        habito.update(sortear_campos(item.get("opcoes", {})))

        if "perfis" in item:
            perfil = random.choice(item["perfis"])
            habito["situacao"] = perfil["situacao"]
            habito.update(sortear_campos(perfil.get("opcoes", {})))

        habitos.append(habito)

    return habitos


def sortear_trabalho(idade, catalogo):
    situacoes = catalogo["situacoes"]
    if idade < IDADE_MINIMA_APOSENTADORIA:
        situacoes = [item for item in situacoes if item != APOSENTADO]

    situacao = random.choice(situacoes)
    trabalho = {"situacao": situacao}

    if situacao == TRABALHO_REMUNERADO:
        ocupacao = random.choice(catalogo["ocupacoes_remuneradas"])
        trabalho.update({
            "ocupacao": ocupacao["ocupacao"],
            "modalidade": random.choice(ocupacao["modalidades"]),
            "rotina": ocupacao["rotina"],
        })

    return trabalho


def sortear_psicossocial(idade, catalogo):
    escolaridades = [
        item for item in catalogo["escolaridade"]
        if idade >= IDADE_MINIMA_ESCOLARIDADE.get(item, 0)
    ]

    trabalho = sortear_trabalho(idade, catalogo["trabalho"])
    rendas = catalogo["renda_pessoal_mensal"]["faixas"]

    if trabalho["situacao"] in (TRABALHO_REMUNERADO, APOSENTADO):
        rendas = [faixa for faixa in rendas if faixa != SEM_RENDA]

    return {
        "escolaridade": random.choice(escolaridades),
        "zona_de_moradia": random.choice(catalogo["zona_de_moradia"]),
        "trabalho": trabalho,
        "renda_pessoal_mensal": random.choice(rendas),
    }


def gerar_caso():
    diagnosticos = carregar_catalogo("diagnosticos.json")
    nomes = carregar_catalogo("nomes.json")
    antecedentes = carregar_catalogo("antecedentes.json")
    medicamentos = carregar_catalogo("medicamentos.json")
    habitos = carregar_catalogo("habitos.json")
    psicossocial = carregar_catalogo("psicossocial.json")

    diagnostico = random.choice(diagnosticos["diagnosticos"])
    identidade = sortear_identidade(diagnostico["id"], nomes)
    antecedentes_pessoais = sortear_antecedentes(diagnostico, antecedentes)

    return {
        "identidade": identidade,
        "diagnostico_referencia": {
            "id": diagnostico["id"],
            "nome": diagnostico["nome"],
        },
        "dados_comuns": sortear_campos(diagnostico.get("opcoes_comuns", {})),
        "manifestacoes": sortear_manifestacoes(
            diagnostico, diagnosticos["sorteio_manifestacoes"]
        ),
        "antecedentes_pessoais": antecedentes_pessoais,
        "antecedentes_familiares": sortear_historico_familiar(antecedentes),
        "medicamentos": sortear_medicamentos(
            medicamentos, antecedentes_pessoais, identidade
        ),
        "habitos": sortear_habitos(habitos),
        "psicossocial": sortear_psicossocial(
            identidade["idade"], psicossocial["psicossocial"]
        ),
        "interacao": sortear_campos(psicossocial["interacao"]),
    }


def imprimir_campos(campos, ignorar=()):
    for chave, valor in campos.items():
        if chave in ignorar:
            continue

        rotulo = chave.replace("_", " ").capitalize()

        if valor is None:
            valor = "não sabe informar"
        elif isinstance(valor, bool):
            valor = "sim" if valor else "não"
        elif isinstance(valor, str):
            valor = valor.replace("_", " ")

        print(f"  {rotulo}: {valor}")


def imprimir_secao(titulo, secao, campo_principal):
    print(f"\n{titulo}:")

    if secao["estado"] == "negado":
        print("  O paciente nega antecedentes conhecidos nesta seção.")
    elif secao["estado"] == "desconhecido":
        print("  O paciente não sabe informar.")
    else:
        for item in secao["itens"]:
            print(f"- {item[campo_principal]}")
            imprimir_campos(item, ignorar=(campo_principal, "id", "cirurgia_id"))


def imprimir_caso(caso):
    identidade = caso["identidade"]
    print(f"Nome: {identidade['nome']} {identidade['sobrenome']}")
    print(f"Idade: {identidade['idade']} anos")
    print(f"Sexo: {identidade['sexo']}")
    print(f"\nDiagnóstico: {caso['diagnostico_referencia']['nome']}")

    if caso["dados_comuns"]:
        print("\nDados do episódio:")
        imprimir_campos(caso["dados_comuns"])

    print("\nManifestações:")
    for item in caso["manifestacoes"]:
        print(f"- {item['tipo']}")
        imprimir_campos(item["detalhes"])

    pessoais = caso["antecedentes_pessoais"]
    imprimir_secao("Doenças e eventos prévios", pessoais["doencas"], "condicao")
    imprimir_secao("Cirurgias", pessoais["cirurgias"], "procedimento")
    imprimir_secao("Internações", pessoais["internacoes"], "motivo")
    imprimir_secao("Alergias", pessoais["alergias"], "substancia")
    imprimir_secao(
        "Histórico familiar", caso["antecedentes_familiares"], "condicao"
    )

    print("\nMedicamentos em uso:")
    medicamentos = caso["medicamentos"]

    if medicamentos["estado"] == "negado":
        print("  O paciente afirma que não usa medicamentos atualmente.")
    elif medicamentos["estado"] == "desconhecido":
        print("  O paciente não sabe informar se usa medicamentos.")
    else:
        for item in medicamentos["itens"]:
            print(f"- Finalidade: {item['finalidade_relatada']}")
            imprimir_campos(item, ignorar=("finalidade_relatada",))

    print("\nHábitos:")
    for item in caso["habitos"]:
        print(f"- {item['nome']}")
        imprimir_campos(item, ignorar=("tipo", "nome"))

    print("\nPerfil psicossocial:")
    perfil = caso["psicossocial"]
    imprimir_campos(perfil, ignorar=("trabalho",))
    print("\nTrabalho:")
    imprimir_campos(perfil["trabalho"])

    print("\nInteração inicial:")
    for chave, rotulo in (
        ("abertura_inicial", "Abertura"),
        ("confianca_inicial", "Confiança"),
    ):
        nivel = caso["interacao"][chave]
        print(f"  {rotulo}: {nivel['valor']}/5. {nivel['descricao']}")


if __name__ == "__main__":
    imprimir_caso(gerar_caso())