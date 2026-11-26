# Script que contém funções auxiliares para manipulação do contexto do simulador, incluindo carregamento de arquivos e construção de descrições do paciente.

import json
from pathlib import Path

# ============================================================
# CARREGAMENTO DE ARQUIVOS
# ============================================================

# Carrega as instruções de um arquivo de prompt.
def carregar_prompt(caminho: Path) -> str:
    with caminho.open(encoding="utf-8") as arquivo:
        return arquivo.read()


# Carrega um prontuário previamente gerado.
def carregar_prontuario(caminho: Path) -> dict:
    with caminho.open(encoding="utf-8") as arquivo:
        return json.load(arquivo)


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

# Extrai a representação textual dos atributos sorteados.
def extrair_textos(atributos: dict) -> list[str]:
    return [
        atributo["texto"].strip()
        for atributo in atributos.values()
    ]


# Reúne os textos de um item e seus respectivos detalhes.
def descrever_item(item: dict) -> str:
    textos = []

    if "texto" in item:
        textos.append(item["texto"].strip())

    textos.extend(
        extrair_textos(item.get("detalhes", {}))
    )

    return " ".join(textos)


# Descreve uma seção que possui estado de conhecimento.
def descrever_secao(secao: dict, *, ignorar_internacoes_cirurgicas: bool = False) -> str:

    if secao["estado"] != "relatado":
        return secao["texto"].strip()

    textos = []

    for item in secao["itens"]:

        if (
            ignorar_internacoes_cirurgicas
            and "cirurgia_id" in item
        ):
            continue

        textos.append(descrever_item(item))

    return "\n\n".join(textos)


# Organiza o conteúdo textual sob um título.
def formatar_secao(titulo: str, conteudo: str) -> str:
    if not conteudo.strip():
        return ""

    return f"{titulo}\n{conteudo}"


# ============================================================
# IDENTIDADE
# ============================================================

# Função para descrever a identidade do paciente, incluindo nome, idade e sexo.
def descrever_identidade(identidade: dict) -> str:
    nome_completo = (
        f"{identidade['nome']} "
        f"{identidade['sobrenome']}"
    )

    sexo = (
        "homem"
        if identidade["sexo"] == "masculino"
        else "mulher"
    )

    idade = identidade["idade"]

    return (
        f"Você vai interpretar {nome_completo}, "
        f"um homem de {idade} anos."
        if sexo == "homem"
        else
        f"Você vai interpretar {nome_completo}, "
        f"uma mulher de {idade} anos."
    )


# ============================================================
# QUADRO CLÍNICO
# ============================================================

# Função para descrever o quadro clínico do paciente, incluindo dados comuns e manifestações específicas.
def descrever_quadro_clinico(quadro_clinico: dict) -> str:
    textos = extrair_textos(quadro_clinico["dados_comuns"])

    for manifestacao in quadro_clinico["manifestacoes"]:
        textos.append(descrever_item(manifestacao))

    return " ".join(textos)


# ============================================================
# ANTECEDENTES PESSOAIS
# ============================================================

# Função para descrever os antecedentes pessoais do paciente, incluindo doenças, cirurgias, internações, alergias e eventos recentes.
def descrever_antecedentes_pessoais(antecedentes: dict) -> str:

    secoes = [
        formatar_secao(
            "Antecedentes crônicos e vasculares investigados:",
            descrever_secao(antecedentes["doencas"]),
        ),
        formatar_secao(
            "Cirurgias:",
            descrever_secao(antecedentes["cirurgias"]),
        ),
        formatar_secao(
            "Outras internações:",
            descrever_secao(
                antecedentes["internacoes"],
                ignorar_internacoes_cirurgicas=True,
            ),
        ),
        formatar_secao(
            "Alergias:",
            descrever_secao(antecedentes["alergias"]),
        ),
        formatar_secao(
            "Eventos recentes:",
            " ".join(
                extrair_textos(
                    antecedentes["eventos_recentes"]
                )
            ),
        ),
    ]

    return "\n\n".join(
        secao for secao in secoes if secao
    )


# ============================================================
# ANTECEDENTES FAMILIARES E MEDICAMENTOS
# ============================================================

# Função para descrever os antecedentes familiares do paciente, incluindo doenças e eventos relevantes na família.
def descrever_antecedentes_familiares(antecedentes: dict) -> str:
    return descrever_secao(antecedentes)

# Função para descrever os medicamentos do paciente, incluindo finalidade e classe dos medicamentos utilizados.
def descrever_medicamentos(medicamentos: dict) -> str:
    return descrever_secao(medicamentos)

# ============================================================
# HÁBITOS DE VIDA
# ============================================================

# Função para descrever os hábitos de vida do paciente, incluindo alimentação, exercícios e outros comportamentos.
def descrever_habitos(habitos: list[dict]) -> str:
    secoes = []

    for habito in habitos:
        secoes.append(
            formatar_secao(
                f"{habito['nome']}:",
                descrever_item(habito),
            )
        )

    return "\n\n".join(
        secao for secao in secoes if secao
    )


# ============================================================
# PERFIL PSICOSSOCIAL
# ============================================================

# Função para descrever o perfil psicossocial do paciente, incluindo escolaridade, zona de moradia, trabalho e renda pessoal mensal.
def descrever_psicossocial(psicossocial: dict) -> str:
    textos = [
        psicossocial["escolaridade"]["texto"],
        psicossocial["zona_de_moradia"]["texto"],
    ]

    textos.extend(
        extrair_textos(psicossocial["trabalho"])
    )

    textos.append(
        psicossocial["renda_pessoal_mensal"]["texto"]
    )

    return " ".join(textos)


# ============================================================
# COMPORTAMENTO DURANTE A CONSULTA
# ============================================================

# Função para descrever a interação do paciente durante a consulta, incluindo abertura inicial e confiança no entrevistador.
def descrever_interacao(interacao: dict) -> str:
    abertura = interacao["abertura_inicial"]
    confianca = interacao["confianca_inicial"]

    return (
        f"Sua abertura inicial durante a consulta é de "
        f"{abertura['valor']} em uma escala de 1 a 5.\n"
        f"{abertura['texto']}\n\n"
        f"Sua confiança inicial no entrevistador é de "
        f"{confianca['valor']} em uma escala de 1 a 5.\n"
        f"{confianca['texto']}"
    )


# ============================================================
# CONSTRUÇÃO DA DESCRIÇÃO DO PACIENTE
# ============================================================

# Função para montar a descrição completa do paciente a partir do prontuário.
def montar_descricao_paciente(prontuario: dict) -> str:
    
    secoes = [
        descrever_identidade(prontuario["identidade"]),

        formatar_secao("QUADRO CLÍNICO", descrever_quadro_clinico(prontuario["quadro_clinico"])),

        formatar_secao("ANTECEDENTES PESSOAIS", descrever_antecedentes_pessoais(prontuario["antecedentes_pessoais"])),

        formatar_secao("ANTECEDENTES FAMILIARES", descrever_antecedentes_familiares(prontuario["antecedentes_familiares"])),

        formatar_secao("MEDICAMENTOS", descrever_medicamentos(prontuario["medicamentos"])),

        formatar_secao("HÁBITOS DE VIDA", descrever_habitos(prontuario["habitos"])),

        formatar_secao("PERFIL PSICOSSOCIAL", descrever_psicossocial(prontuario["psicossocial"])),

        formatar_secao("COMPORTAMENTO DURANTE A CONSULTA", descrever_interacao(prontuario["interacao"])),
    ]

    return "\n\n".join(secao for secao in secoes if secao)


# ============================================================
# CONSTRUÇÃO DO PROMPT COMPLETO
# ============================================================

# Função para montar o prompt completo do tutor, incluindo regras e descrição do paciente.
def montar_system_prompt(regras: str, prontuario: dict) -> str:
    return (
        f"{regras.strip()}\n\n"
        f"{montar_descricao_paciente(prontuario)}"
    )

# ============================================================
# CONSTRUÇÃO DO PRONTUÁRIO RESUMIDO PARA O TUTOR
# ============================================================

# Função para resumir o prontuário do paciente em uma forma mais legível para o tutor.
def resumir_prontuario_tutor(prontuario: dict) -> str:
    return montar_system_prompt("", prontuario)

# Converte valores estruturados em representações legíveis.
def formatar_valor_tutor(valor) -> str:
    if valor is None:
        return "desconhecido"

    if isinstance(valor, bool):
        return "sim" if valor else "não"

    if isinstance(valor, str):
        return valor.replace("_", " ")

    return str(valor)


# Resume os atributos de um item, preservando seus significados.
def resumir_atributos_tutor(atributos: dict) -> str:
    rotulos = {
        "anos_desde_diagnostico":
            "tempo aproximado desde o diagnóstico (anos)",

        "meses_desde_episodio":
            "tempo aproximado desde o episódio (meses)",

        "semanas_desde_evento":
            "tempo aproximado desde o evento (semanas)",

        "distancia_aproximada_ate_dor_metros":
            "distância aproximada até a dor nas condições de esforço descritas (m)",

        "idade_do_familiar_no_diagnostico":
            "idade aproximada ao diagnóstico",

        "idade_do_familiar_no_evento":
            "idade aproximada no evento",

        "viagem_prolongada_ultimas_4_semanas":
            "viagem superior a 4 horas nas últimas 4 semanas",

        "permanencia_no_leito_ultimas_4_semanas":
            "permanência no leito por 3 dias consecutivos ou mais nas últimas 4 semanas",

        "anos_de_tabagismo":
            "duração aproximada do tabagismo (anos)",

        "meses_desde_que_parou":
            "tempo desde a cessação (meses)",

        "cigarros_por_dia_quando_fumava":
            "cigarros por dia antes da cessação",

        "duracao_minutos":
            "duração aproximada (minutos)",
    }

    # Campos cujo texto contém detalhes adicionais relevantes.
    preservar_texto = {
        "historico_de_claudicacao",
        "evolucao",
        "bebida_habitual",
    }

    partes = []

    for campo, opcao in atributos.items():
        rotulo = rotulos.get(
            campo,
            campo.replace("_", " "),
        )

        if campo in preservar_texto:
            partes.append(
                f"{rotulo}: {opcao['texto'].strip()}"
            )
        else:
            valor = formatar_valor_tutor(opcao["valor"])
            partes.append(f"{rotulo}: {valor}")

    return "; ".join(partes)


# Reúne a identificação de um item e seus detalhes.
def resumir_item_tutor(titulo: str, detalhes: dict) -> str:

    resumo = resumir_atributos_tutor(detalhes)

    if resumo:
        return f"{titulo}; {resumo}"

    return titulo


# Resume uma seção com estados relatado, negado e desconhecido.
def resumir_secao_tutor(secao: dict, formatador) -> str:

    if secao["estado"] != "relatado":
        return formatar_valor_tutor(secao["estado"])

    return "\n".join(
        f"- {formatador(item)}"
        for item in secao["itens"]
    )


# ============================================================
# QUADRO CLÍNICO
# ============================================================

# Função para resumir o quadro clínico do paciente em uma forma mais legível para o tutor.
def resumir_quadro_clinico_tutor(quadro: dict) -> str:
    partes = []

    dados_comuns = resumir_atributos_tutor(quadro["dados_comuns"])

    if dados_comuns:
        partes.append(f"Dados comuns: {dados_comuns}")

    for manifestacao in quadro["manifestacoes"]:
        partes.append(
            "- " + resumir_item_tutor(
                manifestacao["tipo"],
                manifestacao["detalhes"],
            )
        )

    return "\n".join(partes)


# ============================================================
# ANTECEDENTES PESSOAIS
# ============================================================

# Função para resumir os antecedentes pessoais do paciente em uma forma mais legível para o tutor.
def resumir_antecedentes_pessoais_tutor(antecedentes: dict) -> str:

    doencas = resumir_secao_tutor(
        antecedentes["doencas"],
        lambda item: resumir_item_tutor(
            item["condicao"],
            item["detalhes"],
        ),
    )

    # Preserva o escopo das condições negadas ou desconhecidas.
    if antecedentes["doencas"]["estado"] != "relatado":
        doencas = antecedentes["doencas"]["texto"].strip()

    cirurgias = resumir_secao_tutor(
        antecedentes["cirurgias"],
        lambda item: resumir_item_tutor(
            (
                f"{item['procedimento']}; "
                f"internação: "
                f"{formatar_valor_tutor(item['houve_internacao'])}"
            ),
            item["detalhes"],
        ),
    )

    internacoes = resumir_secao_tutor(
        antecedentes["internacoes"],
        lambda item: (
            f"Vinculada à cirurgia: {item['motivo']}"
            if "cirurgia_id" in item
            else resumir_item_tutor(
                item["motivo"],
                item["detalhes"],
            )
        ),
    )

    alergias = resumir_secao_tutor(
        antecedentes["alergias"],
        lambda item: resumir_item_tutor(
            item["substancia"],
            item["detalhes"],
        ),
    )

    eventos = resumir_atributos_tutor(
        antecedentes["eventos_recentes"]
    )

    secoes = [
        formatar_secao("Antecedentes crônicos e vasculares investigados:", doencas),
        formatar_secao("Cirurgias:", cirurgias),
        formatar_secao("Internações:", internacoes),
        formatar_secao("Alergias:", alergias),
        formatar_secao("Eventos recentes:", eventos),
    ]

    return "\n".join(secoes)


# ============================================================
# ANTECEDENTES FAMILIARES
# ============================================================

# Função para resumir os antecedentes familiares do paciente em uma forma mais legível para o tutor.
def resumir_familiares_tutor(antecedentes: dict) -> str:

    def formatar_familiar(item: dict) -> str:
        campo_idade = (
            "idade_do_familiar_no_evento"
            if item["tipo"] == "evento"
            else "idade_do_familiar_no_diagnostico"
        )

        idade = formatar_valor_tutor(
            item[campo_idade]
        )

        tipo_idade = (
            "idade aproximada no evento"
            if item["tipo"] == "evento"
            else "idade aproximada ao diagnóstico"
        )

        return (
            f"{item['parentesco']}: "
            f"{item['condicao']}; "
            f"{tipo_idade}: {idade}"
        )

    return resumir_secao_tutor(
        antecedentes,
        formatar_familiar,
    )


# ============================================================
# MEDICAMENTOS
# ============================================================

# Função para resumir os medicamentos do paciente em uma forma mais legível para o tutor.
def resumir_medicamentos_tutor(medicamentos: dict) -> str:

    def formatar_medicamento(item: dict) -> str:
        partes = [
            f"finalidade relatada: {item['finalidade_relatada']}"
        ]

        if "classe_relatada" in item:
            partes.append(
                f"classe relatada: {item['classe_relatada']}"
            )

        return resumir_item_tutor(
            "; ".join(partes),
            item["detalhes"],
        )

    return resumir_secao_tutor(
        medicamentos,
        formatar_medicamento,
    )


# ============================================================
# HÁBITOS DE VIDA
# ============================================================

# Função para resumir os hábitos de vida do paciente em uma forma mais legível para o tutor.
def resumir_habitos_tutor(habitos: list[dict]) -> str:
    partes = []

    for habito in habitos:
        informacoes = []

        if "situacao" in habito:
            informacoes.append(
                formatar_valor_tutor(habito["situacao"])
            )

        detalhes = resumir_atributos_tutor(
            habito["detalhes"]
        )

        if detalhes:
            informacoes.append(detalhes)

        partes.append(
            f"- {habito['nome']}: "
            + "; ".join(informacoes)
        )

    return "\n".join(partes)


# ============================================================
# PERFIL PSICOSSOCIAL
# ============================================================

# Função para resumir o perfil psicossocial do paciente em uma forma mais legível para o tutor.
def resumir_psicossocial_tutor(psicossocial: dict) -> str:

    partes = [
        (
            "Escolaridade: "
            + formatar_valor_tutor(
                psicossocial["escolaridade"]["valor"]
            )
        ),
        (
            "Moradia: "
            + formatar_valor_tutor(
                psicossocial["zona_de_moradia"]["valor"]
            )
        ),
        (
            "Trabalho: "
            + resumir_atributos_tutor(
                psicossocial["trabalho"]
            )
        ),
        (
            "Renda pessoal mensal: "
            + formatar_valor_tutor(
                psicossocial["renda_pessoal_mensal"]["valor"]
            )
        ),
    ]

    return "\n".join(
        f"- {parte}" for parte in partes
    )


# ============================================================
# DESCRIÇÃO COMPLETA PARA O TUTOR
# ============================================================

# Função para montar a descrição completa do paciente em uma forma mais legível para o tutor.
def montar_descricao_tutor(prontuario: dict) -> str:
    identidade = prontuario["identidade"]
    interacao = prontuario["interacao"]

    secoes = [
        formatar_secao(
            "IDENTIFICAÇÃO",
            (
                f"Nome: {identidade['nome']} "
                f"{identidade['sobrenome']}\n"
                f"Idade: {identidade['idade']} anos\n"
                f"Sexo: {identidade['sexo']}"
            ),
        ),

        formatar_secao(
            "QUADRO CLÍNICO",
            resumir_quadro_clinico_tutor(
                prontuario["quadro_clinico"]
            ),
        ),

        formatar_secao(
            "ANTECEDENTES PESSOAIS",
            resumir_antecedentes_pessoais_tutor(
                prontuario["antecedentes_pessoais"]
            ),
        ),

        formatar_secao(
            "ANTECEDENTES FAMILIARES",
            resumir_familiares_tutor(
                prontuario["antecedentes_familiares"]
            ),
        ),

        formatar_secao(
            "MEDICAMENTOS",
            resumir_medicamentos_tutor(
                prontuario["medicamentos"]
            ),
        ),

        formatar_secao(
            "HÁBITOS DE VIDA",
            resumir_habitos_tutor(
                prontuario["habitos"]
            ),
        ),

        formatar_secao(
            "PERFIL PSICOSSOCIAL",
            resumir_psicossocial_tutor(
                prontuario["psicossocial"]
            ),
        ),

        formatar_secao(
            "COMPORTAMENTO INICIAL",
            (
                f"Abertura: "
                f"{interacao['abertura_inicial']['valor']}/5\n"
                f"Confiança: "
                f"{interacao['confianca_inicial']['valor']}/5"
            ),
        ),
    ]

    return "\n\n".join(
        secao for secao in secoes if secao
    )