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
def descrever_secao(
    secao: dict,
    *,
    ignorar_internacoes_cirurgicas: bool = False,
) -> str:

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

def descrever_quadro_clinico(quadro_clinico: dict) -> str:
    textos = extrair_textos(
        quadro_clinico["dados_comuns"]
    )

    for manifestacao in quadro_clinico["manifestacoes"]:
        textos.append(descrever_item(manifestacao))

    return " ".join(textos)


# ============================================================
# ANTECEDENTES PESSOAIS
# ============================================================

def descrever_antecedentes_pessoais(
    antecedentes: dict,
) -> str:

    secoes = [
        formatar_secao(
            "Doenças e eventos clínicos prévios:",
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

def descrever_antecedentes_familiares(
    antecedentes: dict,
) -> str:
    return descrever_secao(antecedentes)


def descrever_medicamentos(medicamentos: dict) -> str:
    return descrever_secao(medicamentos)


# ============================================================
# HÁBITOS DE VIDA
# ============================================================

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

def montar_descricao_paciente(prontuario: dict) -> str:
    secoes = [
        descrever_identidade(
            prontuario["identidade"]
        ),

        formatar_secao(
            "QUADRO CLÍNICO",
            descrever_quadro_clinico(
                prontuario["quadro_clinico"]
            ),
        ),

        formatar_secao(
            "ANTECEDENTES PESSOAIS",
            descrever_antecedentes_pessoais(
                prontuario["antecedentes_pessoais"]
            ),
        ),

        formatar_secao(
            "ANTECEDENTES FAMILIARES",
            descrever_antecedentes_familiares(
                prontuario["antecedentes_familiares"]
            ),
        ),

        formatar_secao(
            "MEDICAMENTOS",
            descrever_medicamentos(
                prontuario["medicamentos"]
            ),
        ),

        formatar_secao(
            "HÁBITOS DE VIDA",
            descrever_habitos(
                prontuario["habitos"]
            ),
        ),

        formatar_secao(
            "PERFIL PSICOSSOCIAL",
            descrever_psicossocial(
                prontuario["psicossocial"]
            ),
        ),

        formatar_secao(
            "COMPORTAMENTO DURANTE A CONSULTA",
            descrever_interacao(
                prontuario["interacao"]
            ),
        ),
    ]

    return "\n\n".join(
        secao for secao in secoes if secao
    )


# ============================================================
# CONSTRUÇÃO DO PROMPT COMPLETO
# ============================================================

def montar_system_prompt(regras: str, prontuario: dict) -> str:
    return (
        f"{regras.strip()}\n\n"
        f"{montar_descricao_paciente(prontuario)}"
    )