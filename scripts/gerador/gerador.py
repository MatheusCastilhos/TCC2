import json
import random
from pathlib import Path


PASTA_CATALOGOS = Path(__file__).resolve().parent / "catalogos"


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

#Função que carrega o catálogo de dados a partir de um arquivo JSON.
def carregar_catalogo(nome_arquivo):
    caminho = PASTA_CATALOGOS / nome_arquivo

    with caminho.open(encoding="utf-8") as arquivo:
        return json.load(arquivo)

#Função que extrai o valor e o texto de uma opção, retornando um dicionário com essas informações.
def extrair_opcao(opcao):
    return {
        "valor": opcao["valor"],
        "texto": opcao["texto"],
    }

#Função que sorteia uma opção aleatória a partir de uma lista de opções.
def sortear_opcao(opcoes):
    return extrair_opcao(random.choice(opcoes))

#Função que sorteia os campos de um dicionário de atributos.
def sortear_campos(atributos):
    return {
        nome: sortear_opcao(opcoes)
        for nome, opcoes in atributos.items()
    }

#Função que verifica a elegibilidade de um item com base nas regras de elegibilidade e na identidade fornecida.
def verificar_elegibilidade(item, identidade):
    regras = item.get("elegibilidade", {})

    if "sexo" in regras:
        if identidade["sexo"] != regras["sexo"]:
            return False

    if "idade_minima" in regras:
        if identidade["idade"] < regras["idade_minima"]:
            return False

    if "idade_maxima" in regras:
        if identidade["idade"] > regras["idade_maxima"]:
            return False

    return True

#Função que filtra uma lista de opções, retornando apenas aquelas que são elegíveis com base na identidade fornecida.
def filtrar_elegiveis(opcoes, identidade):
    return [
        item for item in opcoes
        if verificar_elegibilidade(item, identidade)
    ]

#Função que sorteia uma seção de um questionário ou formulário.
def sortear_secao(estados, opcoes, textos_estados, *, obrigatorios=(), max_adicionais=None):
    estados = list(estados)

    if not opcoes and not obrigatorios:
        estados.remove("relatado")

    estado = ("relatado" if obrigatorios else random.choice(estados))

    secao = {"estado": estado, "itens": []}

    if estado != "relatado":
        secao["texto"] = textos_estados[estado]
        return secao

    minimo = 0 if obrigatorios else 1
    
    maximo = (
        len(opcoes)
        if max_adicionais is None
        else min(max_adicionais, len(opcoes))
    )

    quantidade = random.randint(minimo, maximo)

    secao["itens"] = (
        list(obrigatorios)
        + random.sample(opcoes, quantidade)
    )

    return secao


# Impede que eventos pessoais tenham ocorrido antes do nascimento.
def sortear_tempos(atributos, idade):
    limites = {
        "anos_desde_diagnostico": idade,
        "meses_desde_episodio": idade * 12,
        "semanas_desde_evento": idade * 52,
    }

    resultado = {}

    for campo, opcoes in atributos.items():
        limite = limites.get(campo)

        elegiveis = [
            opcao for opcao in opcoes
            if (
                opcao["valor"] is None
                or limite is None
                or opcao["valor"] <= limite
            )
        ]

        resultado[campo] = sortear_opcao(elegiveis)

    return resultado


# ============================================================
# IDENTIDADE
# ============================================================

#Função que sorteia a identidade de um indivíduo com base no diagnóstico e no catálogo de nomes fornecidos.
def sortear_identidade(diagnostico, catalogo):
    sexo = random.choice(["masculino", "feminino"])

    chave_nomes = (
        "prenomes_masculinos"
        if sexo == "masculino"
        else "prenomes_femininos"
    )

    faixa_etaria = diagnostico["faixa_etaria"]

    return {
        "nome": random.choice(catalogo[chave_nomes]).capitalize(),
        "sobrenome": random.choice(catalogo["sobrenomes"]).capitalize(),
        "idade": random.randint(
            faixa_etaria["minima"],
            faixa_etaria["maxima"],
        ),
        "sexo": sexo,
    }


# ============================================================
# QUADRO CLÍNICO
# ============================================================

#Função que sorteia manifestações clínicas com base no diagnóstico fornecido.
def sortear_manifestacoes(diagnostico):
    disponiveis = diagnostico["manifestacoes"]
    regra = diagnostico["sorteio_manifestacoes"]

    quantidade = random.randint(
        regra["quantidade_minima"],
        len(disponiveis),
    )

    if regra["com_reposicao"]:
        selecionadas = random.choices(
            disponiveis,
            k=quantidade,
        )
    else:
        selecionadas = random.sample(
            disponiveis,
            k=quantidade,
        )

    manifestacoes = []

    for item in selecionadas:
        manifestacoes.append({
            "id": item["id"],
            "categoria": item["categoria"],
            "tipo": item["tipo"],
            "texto": item["texto"],
            "detalhes": sortear_campos(
                item.get("atributos", {})
            ),
        })

    return manifestacoes

#Função que sorteia o quadro clínico de um diagnóstico, incluindo dados comuns e manifestações clínicas.
def sortear_quadro_clinico(diagnostico):
    return {
        "dados_comuns": sortear_campos(
            diagnostico.get("dados_comuns", {})
        ),
        "manifestacoes": sortear_manifestacoes(
            diagnostico
        ),
    }


# ============================================================
# ANTECEDENTES PESSOAIS
# ============================================================

# Função que sorteia doenças com base no diagnóstico, catálogo e identidade fornecidos.
def sortear_doencas(diagnostico, catalogo, identidade):
    estados = catalogo["estados_do_relato"]

    textos = catalogo["textos_estados_por_secao"]["doencas"]

    disponiveis = {
        item["condicao"]: item
        for item in filtrar_elegiveis(
            catalogo["antecedentes"],
            identidade,
        )
    }

    obrigatorios = []

    for exigido in diagnostico.get("antecedentes_pessoais", {}).get("doencas", []):
        item = disponiveis.pop(exigido["condicao"])
        obrigatorios.append(item)

    secao = sortear_secao(estados, list(disponiveis.values()), textos, obrigatorios=obrigatorios)

    registros = []

    for item in secao["itens"]:
        tempos = catalogo["tempos_dos_antecedentes"][
            item["tipo"]
        ]

        registros.append({
            "id": item["id"],
            "condicao": item["condicao"],
            "tipo": item["tipo"],
            "texto": item["texto"],
            "detalhes": sortear_tempos(tempos, identidade["idade"])
        })

    secao["itens"] = registros

    return secao

# Função que sorteia cirurgias com base no catálogo e na identidade fornecidos.
def sortear_cirurgias(catalogo, identidade):
    
    secao = sortear_secao(catalogo["estados_do_relato"], filtrar_elegiveis(catalogo["cirurgias"], identidade),
        catalogo["textos_estados_por_secao"]["cirurgias"]
    )

    registros = []

    for item in secao["itens"]:
        registros.append({
            "id": item["id"],
            "procedimento": item["procedimento"],
            "houve_internacao": item["houve_internacao"],
            "texto": item["texto"],
            "detalhes": sortear_tempos(
                catalogo["tempos_de_cirurgias_e_internacoes"],
                identidade["idade"],
            ),
        })

    secao["itens"] = registros

    return secao

# Função que sorteia internações com base no catálogo, identidade e cirurgias fornecidos.
def sortear_internacoes(catalogo, identidade, cirurgias):
    obrigatorias = []

    # Cirurgias com internação geram obrigatoriamente
    # um registro correspondente, sem novo sorteio de tempo.
    for cirurgia in cirurgias["itens"]:

        if cirurgia["houve_internacao"]:
            obrigatorias.append({
                "cirurgia_id": cirurgia["id"],
                "motivo": cirurgia["procedimento"],
                "detalhes": cirurgia["detalhes"],
            })

    secao = sortear_secao(
        catalogo["estados_do_relato"],
        filtrar_elegiveis(catalogo["internacoes_clinicas"], identidade),
        catalogo["textos_estados_por_secao"]["internacoes"],
        obrigatorios=obrigatorias,
    )

    registros = []

    for item in secao["itens"]:

        if "cirurgia_id" in item:
            registros.append(item)
            continue

        registros.append({
            "id": item["id"],
            "motivo": item["motivo"],
            "texto": item["texto"],
            "detalhes": sortear_tempos(
                catalogo["tempos_de_cirurgias_e_internacoes"],
                identidade["idade"],
            ),
        })

    secao["itens"] = registros

    return secao

# Função que sorteia alergias com base no catálogo e na identidade fornecidos.
def sortear_alergias(catalogo, identidade):
    secao = sortear_secao(
        catalogo["estados_do_relato"],
        filtrar_elegiveis(catalogo["alergias"], identidade),
        catalogo["textos_estados_por_secao"]["alergias"],
    )

    registros = []

    for item in secao["itens"]:
        registros.append({
            "id": item["id"],
            "substancia": item["substancia"],
            "texto": item["texto"],
            "detalhes": sortear_campos(
                item.get("atributos", {})
            ),
        })

    secao["itens"] = registros

    return secao

# Função que sorteia antecedentes pessoais, incluindo doenças, cirurgias, internações, alergias e eventos recentes.
def sortear_antecedentes(diagnostico, catalogo, identidade):

    doencas = sortear_doencas(diagnostico, catalogo, identidade)

    cirurgias = sortear_cirurgias(catalogo, identidade)

    internacoes = sortear_internacoes(catalogo, identidade, cirurgias)

    return {
        "doencas": doencas,
        "cirurgias": cirurgias,
        "internacoes": internacoes,
        "alergias": sortear_alergias(
            catalogo,
            identidade,
        ),
        "eventos_recentes": sortear_campos(
            catalogo["eventos_recentes"]
        ),
    }


# ============================================================
# ANTECEDENTES FAMILIARES
# ============================================================

# Função que sorteia o histórico familiar com base no catálogo fornecido.
def sortear_historico_familiar(catalogo):
    opcoes = catalogo["antecedentes_familiares"]

    secao = sortear_secao(catalogo["estados_do_relato"], opcoes["condicoes"],
        catalogo["textos_estados_por_secao"]["antecedentes_familiares"],
    )

    registros = []

    for item in secao["itens"]:
        parentesco = sortear_opcao(opcoes["parentescos"])

        idade = sortear_opcao(opcoes["idades_do_familiar_no_diagnostico_ou_evento"])

        campo_idade = (
            "idade_do_familiar_no_evento"
            if item["tipo"] == "evento"
            else "idade_do_familiar_no_diagnostico"
        )

        texto = (
            f"{parentesco['texto']} "
            f"{item['texto']} "
            f"{idade['texto']}."
        )

        registros.append({
            "parentesco": parentesco["valor"],
            "condicao": item["condicao"],
            "tipo": item["tipo"],
            campo_idade: idade["valor"],
            "texto": texto,
        })

    secao["itens"] = registros

    return secao


# ============================================================
# MEDICAMENTOS
# ============================================================

# Função que sorteia medicamentos com base no catálogo, antecedentes pessoais e identidade fornecidos.
def sortear_medicamentos(catalogo, antecedentes_pessoais, identidade):
    
    doencas = antecedentes_pessoais["doencas"]["itens"]

    ids_doencas = {item["id"] for item in doencas}

    elegiveis = []

    for medicamento in catalogo["medicamentos"]:

        if not verificar_elegibilidade(medicamento, identidade):
            continue

        antecedente = medicamento.get(
            "requer_antecedente"
        )

        if (
            antecedente is not None
            and antecedente not in ids_doencas
        ):
            continue

        elegiveis.append(medicamento)

    secao = sortear_secao(
        catalogo["estados_uso_atual"],
        elegiveis,
        catalogo["textos_estados"],
    )

    registros = []

    for item in secao["itens"]:
        registro = {
            "finalidade_relatada": item[
                "finalidade_relatada"
            ],
            "texto": item["texto"],
            "detalhes": sortear_campos(
                item.get("atributos", {})
            ),
        }

        if "classe_relatada" in item:
            registro["classe_relatada"] = item[
                "classe_relatada"
            ]

        registros.append(registro)

    secao["itens"] = registros

    return secao


# ============================================================
# HÁBITOS DE VIDA
# ============================================================

# Função que sorteia os atributos de tabagismo.
def sortear_atributos_tabagismo(atributos, identidade, restricoes):

    resultado = sortear_campos({
        campo: opcoes
        for campo, opcoes in atributos.items()
        if campo != "anos_de_tabagismo"
    })

    if "anos_de_tabagismo" not in atributos:
        return resultado

    meses_desde_que_parou = resultado.get("meses_desde_que_parou", {"valor": 0})["valor"]

    idade_minima_inicio = restricoes["idade_minima_inicio"]

    maximo_meses = ((identidade["idade"] - idade_minima_inicio) * 12 - meses_desde_que_parou)

    elegiveis = [
        opcao
        for opcao in atributos["anos_de_tabagismo"]
        if (
            opcao["valor"] is None
            or opcao["valor"] * 12 <= maximo_meses
        )
    ]

    resultado["anos_de_tabagismo"] = sortear_opcao(
        elegiveis
    )

    return resultado

# Função que sorteia os hábitos de vida com base no catálogo e na identidade fornecidos.
def sortear_habitos(catalogo, identidade):
    habitos = []

    for item in catalogo["habitos"]:
        habito = {
            "tipo": item["id"],
            "nome": item["nome"],
        }

        atributos = dict(
            item.get("atributos", {})
        )

        if "perfis" in item:
            perfil = random.choice(
                filtrar_elegiveis(
                    item["perfis"],
                    identidade,
                )
            )

            habito["situacao"] = perfil["situacao"]
            habito["texto"] = perfil["texto"]

            atributos.update(
                perfil.get("atributos", {})
            )

        if item["id"] == "tabagismo":
            detalhes = sortear_atributos_tabagismo(
                atributos,
                identidade,
                item["restricoes"],
            )
        else:
            detalhes = sortear_campos(atributos)

        habito["detalhes"] = detalhes

        habitos.append(habito)

    return habitos


# ============================================================
# PERFIL PSICOSSOCIAL
# ============================================================

# Função que sorteia o trabalho e a situação ocupacional com base no catálogo e na identidade fornecidos.
def sortear_trabalho(catalogo, identidade):
    situacao = random.choice(filtrar_elegiveis(catalogo["situacoes"], identidade))

    trabalho = {"situacao": extrair_opcao(situacao)}

    if situacao["requer_perfil_ocupacional"]:
        perfil = random.choice(
            filtrar_elegiveis(catalogo["perfis_ocupacionais"], identidade))

        trabalho["perfil_ocupacional"] = extrair_opcao(perfil)

        modalidades = [
            item
            for item in catalogo["modalidades"]
            if item["valor"] in perfil[
                "modalidades_permitidas"
            ]
        ]

        trabalho["modalidade"] = sortear_opcao(modalidades)

    return trabalho, situacao["requer_renda_pessoal"]

# Função que sorteia o perfil psicossocial com base no catálogo e na identidade fornecidos.
def sortear_psicossocial(catalogo, identidade):
    escolaridades = filtrar_elegiveis(catalogo["escolaridade"], identidade)

    trabalho, requer_renda = sortear_trabalho(catalogo["trabalho"], identidade)

    rendas = catalogo["renda_pessoal_mensal"]["faixas"]

    if requer_renda:
        rendas = [
            item
            for item in rendas
            if item["valor"] != "sem renda pessoal"
        ]

    return {
        "escolaridade": sortear_opcao(escolaridades),
        "zona_de_moradia": sortear_opcao(catalogo["zona_de_moradia"]),
        "trabalho": trabalho,
        "renda_pessoal_mensal": sortear_opcao(rendas),
    }

# Função que sorteia a interação inicial com base no catálogo fornecido.
def sortear_interacao(catalogo):
    return {
        "abertura_inicial": sortear_opcao(catalogo["abertura_inicial"]),
        "confianca_inicial": sortear_opcao(catalogo["confianca_inicial"]),
    }


# ============================================================
# GERAÇÃO DO PRONTUÁRIO OCULTO
# ============================================================

# Função que gera um caso clínico completo.
def gerar_caso():
    
    diagnosticos = carregar_catalogo("diagnosticos.json")
    nomes = carregar_catalogo("nomes.json")
    antecedentes = carregar_catalogo("antecedentes.json")
    medicamentos = carregar_catalogo("medicamentos.json")
    habitos = carregar_catalogo("habitos.json")
    psicossocial = carregar_catalogo("psicossocial.json")

    diagnostico = random.choice(diagnosticos["diagnosticos"])

    identidade = sortear_identidade(diagnostico, nomes)

    antecedentes_pessoais = sortear_antecedentes(diagnostico, antecedentes, identidade)

    return {
        "identidade": identidade,

        "diagnostico_referencia": {"id": diagnostico["id"], "nome": diagnostico["nome"]},

        "quadro_clinico": sortear_quadro_clinico(diagnostico),

        "antecedentes_pessoais": antecedentes_pessoais,

        "antecedentes_familiares": sortear_historico_familiar(antecedentes),

        "medicamentos": sortear_medicamentos(medicamentos, antecedentes_pessoais, identidade),

        "habitos": sortear_habitos(habitos, identidade),

        "psicossocial": sortear_psicossocial(psicossocial["psicossocial"], identidade),

        "interacao": sortear_interacao(psicossocial["interacao"])
    }


# ============================================================
# TESTE INDEPENDENTE DO GERADOR
# ============================================================

# Função que imprime o caso clínico gerado em formato JSON.
def imprimir_caso(caso):
    print(json.dumps(caso, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    imprimir_caso(gerar_caso())