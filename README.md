# Arquitetura de IA Local para Simulação de Casos Clínicos Baseados em Protocolos por Geração Combinatória

Projeto desenvolvido no âmbito do Trabalho de Conclusão de Curso II (TCC II) do curso de Informática Biomédica da Universidade Federal de Ciências da Saúde de Porto Alegre (UFCSPA).

O trabalho investiga a viabilidade técnica de uma arquitetura baseada em modelos de linguagem de grande escala (LLMs), executados localmente, para a simulação de anamneses clínicas com pacientes sintéticos e a geração de devolutivas educacionais fundamentadas nos princípios do método socrático.

A arquitetura integra a geração combinatória de casos clínicos, a representação de pacientes por meio de LLMs, a avaliação da condução da entrevista e o monitoramento de desempenho computacional.

A aplicação pode ser utilizada pelo terminal ou por uma interface web local desenvolvida com Gradio.

> **Aviso:** este projeto constitui uma prova de conceito de finalidade acadêmica e educacional. Os casos clínicos são sintéticos, e as respostas produzidas pelos modelos podem apresentar inconsistências. A aplicação não deve ser utilizada para diagnóstico, tratamento ou tomada de decisões assistenciais reais.

## Sumário

- [Funcionalidades](#funcionalidades)
- [Geração dos casos clínicos](#geração-dos-casos-clínicos)
- [Arquitetura](#arquitetura)
- [Fluxo de execução](#fluxo-de-execução)
- [Tecnologias utilizadas](#tecnologias-utilizadas)
- [Ambiente experimental](#ambiente-experimental)
- [Instalação e execução](#instalação-e-execução)
- [Organização do projeto](#organização-do-projeto)
- [Registros das sessões](#registros-das-sessões)
- [Exportação dos registros](#exportação-dos-registros)
- [Métricas computacionais](#métricas-computacionais)
- [Configuração e personalização](#configuração-e-personalização)
- [Reprodutibilidade](#reprodutibilidade)
- [Avaliação experimental](#avaliação-experimental)
- [Privacidade e armazenamento](#privacidade-e-armazenamento)
- [Limitações](#limitações)
- [Trabalhos futuros](#trabalhos-futuros)
- [Contexto acadêmico](#contexto-acadêmico)
- [Como citar](#como-citar)
- [Licença](#licença)

## Funcionalidades

- Geração combinatória de prontuários clínicos sintéticos.
- Seleção aleatória de condições clínicas de referência.
- Geração de características clínicas, demográficas, comportamentais e psicossociais.
- Simulação de pacientes com diferentes perfis comunicativos.
- Entrevista clínica em linguagem natural.
- Registro da hipótese diagnóstica do entrevistador.
- Possibilidade de concluir a entrevista sem formular uma hipótese diagnóstica.
- Interrupção manual da simulação em caso de quebra de personagem.
- Avaliação da condução da anamnese.
- Comparação da hipótese diagnóstica com o diagnóstico de referência.
- Geração de questionamentos reflexivos fundamentados no método socrático.
- Geração automática de relatórios em PDF.
- Interface web local e interface pelo terminal.
- Registro de conversas, prontuários, prompts e devolutivas.
- Monitoramento de desempenho e utilização de hardware.
- Exportação consolidada dos registros experimentais.
- Execução local dos modelos de linguagem por meio do Ollama.

## Geração dos casos clínicos

Os pacientes simulados são gerados a partir de catálogos estruturados em JSON, contendo parâmetros clínicos e não clínicos previamente definidos.

A geração utiliza combinações aleatórias sujeitas a regras de elegibilidade, obrigatoriedade e dependência entre parâmetros, buscando preservar a coerência interna dos prontuários.

O sistema contempla cinco condições clínicas de referência relacionadas à cirurgia vascular:

| Condição clínica | Caracterização |
| --- | --- |
| Varizes sintomáticas dos membros inferiores | Manifestações relacionadas à doença venosa dos membros inferiores. |
| Doença arterial obstrutiva periférica (DAOP) | Apresentação clínica caracterizada por claudicação intermitente. |
| Trombose venosa profunda (TVP) | Apresentação aguda sintomática de membro inferior. |
| Úlcera do pé associada ao diabetes mellitus e à DAOP | Ulceração do pé em paciente com diabetes mellitus e doença arterial obstrutiva periférica. |
| Estenose carotídea sintomática | Apresentação caracterizada por amaurose fugaz. |

A condição clínica de referência é selecionada aleatoriamente a cada nova sessão. As demais características do paciente são sorteadas conforme as regras associadas à condição selecionada e aos demais parâmetros do prontuário.

### Catálogos

Os catálogos estão localizados em `scripts/gerador/catalogos/`.

| Catálogo | Conteúdo |
| --- | --- |
| `diagnosticos.json` | Condições clínicas de referência, manifestações, características dos sintomas e restrições associadas. |
| `antecedentes.json` | Doenças preexistentes, cirurgias, internações, alergias, eventos recentes e antecedentes familiares. |
| `medicamentos.json` | Medicamentos e regras de associação com antecedentes clínicos. |
| `habitos.json` | Tabagismo, consumo de álcool, atividade física, alimentação e sono. |
| `nomes.json` | Prenomes e sobrenomes utilizados na composição das identidades sintéticas. |
| `psicossocial.json` | Características socioeconômicas, ocupacionais, psicossociais e comportamentais. |

Os catálogos clínicos incluem referências a diretrizes, protocolos e publicações científicas utilizados na definição dos parâmetros. Quando disponíveis, são registrados identificadores DOI, endereços eletrônicos, páginas consultadas e descrições dos aspectos fundamentados pelas respectivas fontes.

O catálogo de nomes utiliza como referência os rankings nacionais disponibilizados pelo IBGE a partir do Censo Demográfico de 2022.

Os parâmetros e suas possibilidades de combinação foram definidos pelo pesquisador para os fins da simulação. As distribuições utilizadas nos sorteios não representam necessariamente a prevalência das doenças ou das características clínicas na população.

### Geração combinatória e modelos de linguagem

A geração dos prontuários é realizada por um algoritmo em Python, sem utilizar uma LLM para criar os dados clínicos.

Essa separação permite estabelecer previamente as informações que constituem cada caso e utilizá-las como referência para a análise das respostas produzidas durante a entrevista.

A LLM é responsável por interpretar o prontuário gerado e representar o paciente durante a interação com o entrevistador, não por definir o diagnóstico ou criar livremente sua história clínica.

### Espaço combinatório

Considerando os cinco diagnósticos, suas manifestações clínicas e respectivos atributos, o algoritmo contempla 6.669 configurações clínicas distintas. Ao incorporar os demais parâmetros demográficos, clínicos, psicossociais e comportamentais, o espaço combinatório teórico corresponde a aproximadamente 6,04 × 10<sup>37</sup> configurações de pacientes, desconsiderando os nomes e sobrenomes.

Esses valores correspondem às possibilidades teóricas de combinação dos parâmetros, considerando as restrições implementadas, e não à quantidade de casos efetivamente simulados ou clinicamente validados.

### Informações desconhecidas

Os prontuários distinguem, quando aplicável, informações relatadas, negadas e desconhecidas.

Essa distinção é preservada na construção do contexto encaminhado ao modelo, permitindo representar situações em que o paciente desconhece determinados aspectos de sua história clínica.

A fidelidade da representação desses estados depende da capacidade do modelo de seguir as instruções recebidas.

### Perfil comunicativo

Cada paciente recebe um perfil comunicativo sorteado em uma escala de cinco níveis:

| Nível | Perfil |
| --- | --- |
| 1 | Muito reservado |
| 2 | Reservado |
| 3 | Intermediário |
| 4 | Comunicativo |
| 5 | Muito comunicativo |

O perfil orienta a extensão das respostas e a quantidade de informações fornecidas espontaneamente durante a entrevista.

Essa característica não modifica os fatos presentes no prontuário. Informações conhecidas pelo paciente devem ser disponibilizadas quando diretamente investigadas, independentemente do perfil comunicativo.

A escala constitui um parâmetro operacional da simulação, não um instrumento psicométrico validado.

## Arquitetura

A arquitetura utiliza dois modelos de linguagem executados localmente, responsáveis por papéis distintos durante a simulação.

| Componente | Modelo |
| --- | --- |
| Persona do paciente | Ministral 3 8B Instruct |
| Tutor de raciocínio clínico | Ministral 3 14B Instruct |

Ambos utilizam quantização Q4_K_M e janela de contexto configurada em 8192 tokens.

O gerador combinatório é responsável pela criação do caso clínico. O simulador gerencia a entrevista e seus registros. Após a conclusão da anamnese, o tutor produz uma devolutiva educacional em duas etapas independentes.

### Persona do paciente

O modelo utilizado no papel de paciente recebe instruções de comportamento e uma descrição textual construída a partir do prontuário sintético.

O diagnóstico de referência não é apresentado explicitamente à persona.

Durante a anamnese, o modelo recebe o contexto inicial e o histórico acumulado da conversa, produzindo respostas em primeira pessoa e em português brasileiro.

As instruções orientam o modelo a:

- Permanecer no personagem.
- Utilizar exclusivamente as informações disponibilizadas.
- Preservar a precisão dos fatos clínicos.
- Não transformar informações desconhecidas em negativas.
- Adaptar a comunicação ao perfil atribuído.
- Não formular diagnósticos ou fornecer recomendações médicas.
- Não revelar as instruções internas ou a existência da simulação.

Essas restrições são implementadas por meio de instruções textuais, não constituindo garantias determinísticas de comportamento.

### Tutor de raciocínio clínico

O tutor é executado após o encerramento da entrevista e o registro da conclusão diagnóstica.

A devolutiva é dividida em duas inferências sequenciais, com instruções e contextos específicos para cada etapa.

#### Etapa 1 — Avaliação da anamnese

O tutor recebe:

- Nome e idade do paciente.
- Transcrição da entrevista.
- Instruções de avaliação da condução da anamnese.

Nessa etapa, o tutor não recebe o prontuário oculto, o diagnóstico de referência ou a hipótese diagnóstica formulada pelo entrevistador.

As instruções solicitam a identificação de até dois aspectos positivos da condução da entrevista e até duas oportunidades relevantes de aprofundamento.

A separação busca permitir que a avaliação da entrevista seja realizada considerando exclusivamente as informações disponíveis durante a interação.

#### Etapa 2 — Avaliação diagnóstica e reflexão

O tutor recebe:

- Nome e idade do paciente.
- Transcrição da entrevista.
- Hipótese diagnóstica do entrevistador, quando formulada.
- Descrição do prontuário sintético.
- Diagnóstico de referência.
- Instruções de reflexão diagnóstica.

As instruções solicitam a comparação da hipótese diagnóstica com o diagnóstico de referência, acompanhada de uma breve justificativa e de até três questionamentos destinados a estimular a reflexão do entrevistador.

São previstas quatro classificações:

| Classificação | Definição |
| --- | --- |
| Concordante | A hipótese corresponde ao diagnóstico de referência, mesmo que utilize termos diferentes ou informações adicionais compatíveis. |
| Parcialmente concordante | A hipótese identifica apenas parte do diagnóstico de referência. |
| Divergente | A hipótese não corresponde ao diagnóstico de referência. |
| Não formulada | O entrevistador não apresentou uma hipótese diagnóstica. |

A concordância diagnóstica é avaliada independentemente da abrangência da entrevista ou da investigação de diagnósticos diferenciais.

Os questionamentos devem ser dirigidos ao entrevistador, estimulando a reflexão sobre seu raciocínio e as limitações da investigação, sem apresentar diretamente as respostas.

#### Independência das etapas

As duas inferências são executadas utilizando o mesmo modelo de linguagem, mas com conjuntos independentes de mensagens.

A resposta produzida na primeira etapa não é encaminhada à segunda.

O modelo é mantido carregado entre as etapas, evitando a necessidade de um novo carregamento completo dos pesos a cada inferência, e seu descarregamento é solicitado ao final da segunda etapa.

### Consolidação da devolutiva

As respostas do tutor são produzidas em Markdown e consolidadas em um relatório PDF.

A aplicação verifica a presença de conteúdo nas respostas e identifica encerramentos por limite de geração nas etapas do tutor.

Não é realizada validação semântica automatizada das observações, da classificação diagnóstica ou dos questionamentos produzidos.

O diagnóstico de referência apresentado em uma seção própria do relatório é recuperado diretamente do prontuário sintético, independentemente da resposta gerada pelo modelo.

A devolutiva possui caráter unidirecional e é disponibilizada após o encerramento da anamnese. A implementação atual não contempla um diálogo socrático interativo, no qual novos questionamentos são elaborados a partir das respostas do estudante.

## Fluxo de execução

### 1. Preparação do caso

A aplicação gera um prontuário sintético a partir dos catálogos disponíveis.

Uma pasta numerada é criada em `registros/`, contendo o prontuário e os demais arquivos associados à sessão.

O contexto inicial da persona é construído e registrado para auditoria.

### 2. Anamnese

O modelo utilizado no papel de paciente é carregado antes do início da entrevista.

Inicialmente, o entrevistador tem acesso apenas ao nome e à idade do paciente. As demais informações devem ser obtidas durante a anamnese.

As perguntas e respostas são registradas juntamente com suas respectivas marcações temporais.

### 3. Conclusão diagnóstica

Ao finalizar a entrevista, o entrevistador informa sua hipótese diagnóstica.

Caso não consiga formular uma hipótese, pode utilizar a opção correspondente, sem impedir a geração da devolutiva educacional.

### 4. Avaliação pelo tutor

Após o registro da conclusão, a aplicação solicita o descarregamento do modelo utilizado como paciente.

O tutor é então executado nas etapas de avaliação da anamnese e reflexão diagnóstica.

### 5. Geração do relatório

As respostas do tutor são consolidadas em um relatório PDF, contendo:

- Identificação da sessão.
- Avaliação da anamnese.
- Diagnóstico de referência do caso sintético.
- Avaliação da hipótese diagnóstica.
- Questionamentos reflexivos.
- Avisos sobre a natureza educacional e as limitações da devolutiva.

Na interface web, a aplicação tenta abrir automaticamente o relatório no navegador padrão. Caso não consiga, disponibiliza o arquivo para acesso manual.

### Interrupção da entrevista

Caso seja identificada uma quebra de personagem, o entrevistador pode interromper a sessão por meio da opção correspondente.

Nessa situação, os registros produzidos até o momento da interrupção são preservados, mas a devolutiva educacional não é gerada.

A identificação da quebra de personagem é realizada pelo entrevistador, não por um mecanismo automatizado de validação.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
| --- | --- |
| Python | Desenvolvimento e integração dos componentes. |
| Ollama | Execução local dos modelos de linguagem. |
| Ministral 3 | Modelos de linguagem utilizados na configuração atual. |
| Gradio | Interface web local. |
| ReportLab | Geração dos relatórios PDF. |
| Mistune | Interpretação do Markdown produzido pelo tutor. |
| psutil | Monitoramento dos processos e recursos computacionais. |
| NVIDIA Management Library (NVML) | Monitoramento de GPU e VRAM. |
| JSON | Catálogos de parâmetros e prontuários sintéticos. |
| JSONL | Registros de auditoria dos modelos de linguagem. |
| CSV | Armazenamento das métricas computacionais. |
| CSS | Personalização visual da interface web. |
| JavaScript | Controle do tema visual da interface. |

## Ambiente experimental

A aplicação foi desenvolvida e experimentada no seguinte ambiente:

### Hardware

| Componente | Configuração |
| --- | --- |
| Processador | AMD Ryzen 5 3600 |
| CPUs lógicas | 12 |
| Memória RAM | 32 GB DDR4 |
| GPU | NVIDIA GeForce GTX 1660 SUPER |
| Memória da GPU | 6 GB de VRAM |

### Software

| Componente | Versão |
| --- | --- |
| Sistema operacional | Windows 11 Pro |
| Terminal | PowerShell |
| Python | 3.12.10 |
| Ollama | 0.40.14 |
| Biblioteca Python do Ollama | 0.6.3 |
| Gradio | 6.32.0 |
| psutil | 7.2.2 |
| nvidia-ml-py | 13.615.71 |
| ReportLab | 5.1.0 |
| Mistune | 3.2.1 |

### Modelos de linguagem

| Parâmetro | Persona | Tutor |
| --- | --- | --- |
| Modelo | Ministral 3 8B Instruct | Ministral 3 14B Instruct |
| Quantização | Q4_K_M | Q4_K_M |
| Contexto | 8192 tokens | 8192 tokens |
| Identificador local | `1922accd5827` | `4760c35aeb9d` |
| Tamanho em disco | 6,0 GB | 9,1 GB |

Identificadores utilizados no Ollama:

```text
ministral-3:8b-instruct-2512-q4_K_M
ministral-3:14b-instruct-2512-q4_K_M
```

Os tamanhos e identificadores correspondem aos modelos disponíveis no ambiente experimental.

As configurações de hardware apresentadas não constituem requisitos mínimos formalmente estabelecidos. O desempenho pode variar conforme o equipamento, os modelos, os drivers e as configurações do ambiente.

## Instalação e execução

As instruções a seguir consideram um ambiente Windows com PowerShell, correspondente ao ambiente utilizado no desenvolvimento.

### Pré-requisitos

- Git.
- Python 3.12.
- Ollama.
- Espaço disponível em disco para instalação das dependências e dos modelos.
- GPU NVIDIA e drivers compatíveis com NVML para reprodução integral do monitoramento de hardware.

O Python e o Ollama devem estar disponíveis no PATH do sistema.

A execução em outros sistemas operacionais e configurações de hardware não foi formalmente avaliada.

### 1. Clonar o repositório

```powershell
git clone https://github.com/MatheusCastilhos/TCC2.git
cd TCC2
```

Os comandos das etapas seguintes devem ser executados na raiz do projeto.

### 2. Preparar o ambiente Python

Crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

Para reproduzir as versões das dependências diretas e transitivas presentes no ambiente experimental, utilize alternativamente:

```powershell
python -m pip install -r requirements-lock.txt
```

O arquivo `requirements-lock.txt` foi obtido a partir das dependências instaladas no ambiente utilizado no desenvolvimento.

Verifique a consistência das dependências:

```powershell
python -m pip check
```

### 3. Iniciar o servidor Ollama

Em um terminal separado, na raiz do projeto, configure a pasta de armazenamento dos modelos:

```powershell
$env:OLLAMA_MODELS = Join-Path -Path (Get-Location).Path -ChildPath "models"
```

Inicie o servidor:

```powershell
ollama serve
```

Mantenha esse terminal aberto durante a execução do simulador.

A variável `OLLAMA_MODELS` é aplicada ao servidor iniciado nesse terminal. Caso o aplicativo Ollama já esteja em execução na bandeja do Windows e utilizando a porta 11434, encerre essa instância antes de iniciar o servidor manualmente.

### 4. Baixar os modelos

Em outro terminal, com o servidor Ollama em execução:

```powershell
ollama pull ministral-3:8b-instruct-2512-q4_K_M
ollama pull ministral-3:14b-instruct-2512-q4_K_M
```

Verifique os modelos disponíveis:

```powershell
ollama list
```

Essa etapa é necessária apenas quando os modelos ainda não estão disponíveis no ambiente local.

Os pesos dos modelos não são distribuídos neste repositório.

### 5. Executar a aplicação

Ative o ambiente virtual, caso ainda não esteja ativo:

```powershell
.\.venv\Scripts\Activate.ps1
```

#### Interface web

```powershell
python main_web.py
```

A aplicação é executada localmente e tenta abrir automaticamente a interface no navegador padrão.

O servidor Gradio é configurado para utilizar o endereço `127.0.0.1`, sem compartilhamento público.

#### Interface pelo terminal

```powershell
python main.py
```

A entrevista é realizada diretamente no terminal.

Os seguintes comandos estão disponíveis:

| Comando | Finalidade |
| --- | --- |
| `/sair` | Finalizar a entrevista e prosseguir para a conclusão diagnóstica. |
| `/fuga` | Interromper a sessão por quebra de personagem. |
| `/naosei` | Registrar a ausência de hipótese diagnóstica na etapa de conclusão. |

Ambas as interfaces utilizam a mesma arquitetura de geração dos casos, inferência e avaliação pelo tutor.

### 6. Encerrar a aplicação

A interface web possui mecanismos de encerramento associados à conclusão ou interrupção da sessão.

A execução também pode ser interrompida pelo terminal utilizando `Ctrl+C`.

Após concluir a utilização da aplicação, o servidor Ollama iniciado manualmente pode ser encerrado utilizando `Ctrl+C` em seu respectivo terminal.

## Organização do projeto

```text
TCC2/
├── .gitignore
├── README.md
├── requirements.txt
├── requirements-lock.txt
├── main.py
├── main_web.py
├── exportar_sessao.py
├── LICENSE
├── CITATION.cff
│
├── prompts/
│   ├── persona_paciente.txt
│   ├── tutor_anamnese.txt
│   └── tutor_reflexao.txt
│
└── scripts/
    ├── __init__.py
    ├── inferencia.py
    ├── pipeline.py
    │
    ├── gerador/
    │   ├── __init__.py
    │   ├── gerador.py
    │   └── catalogos/
    │       ├── antecedentes.json
    │       ├── diagnosticos.json
    │       ├── habitos.json
    │       ├── medicamentos.json
    │       ├── nomes.json
    │       └── psicossocial.json
    │
    ├── simulador/
    │   ├── __init__.py
    │   ├── chat.py
    │   ├── contexto.py
    │   ├── hardware.py
    │   ├── historico.py
    │   ├── logs.py
    │   └── metricas.py
    │
    ├── feedback/
    │   ├── __init__.py
    │   ├── avaliacao.py
    │   ├── tutor.py
    │   └── relatorio.py
    │
    └── interface/
        ├── __init__.py
        ├── app.py
        ├── controle.py
        ├── layout.py
        └── assets/
            ├── estilos.css
            └── tema.js
```

Os diretórios `.venv/`, `models/` e `registros/` são criados localmente conforme a preparação do ambiente e a utilização da aplicação, não sendo incluídos no versionamento.

### Pontos de entrada

| Arquivo | Responsabilidade |
| --- | --- |
| `main.py` | Execução da simulação pelo terminal. |
| `main_web.py` | Execução da simulação pela interface web. |
| `exportar_sessao.py` | Consolidação dos registros experimentais em arquivos TXT. |

### Módulos de integração

| Arquivo | Responsabilidade |
| --- | --- |
| `scripts/pipeline.py` | Integração do gerador, simulador, tutor e geração de relatórios. |
| `scripts/inferencia.py` | Comunicação com o Ollama, gerenciamento da coleta de hardware e registro das métricas das chamadas. |

### Geração dos casos

| Arquivo | Responsabilidade |
| --- | --- |
| `gerador/gerador.py` | Carregamento dos catálogos, sorteio dos parâmetros, aplicação das restrições e construção dos prontuários sintéticos. |
| `gerador/catalogos/` | Armazenamento dos parâmetros disponíveis para geração dos casos. |

### Simulação e monitoramento

| Arquivo | Responsabilidade |
| --- | --- |
| `simulador/chat.py` | Gerenciamento do ciclo de vida da entrevista, mensagens, turnos e conclusão diagnóstica. |
| `simulador/contexto.py` | Construção das representações textuais dos prontuários utilizadas pelos modelos. |
| `simulador/hardware.py` | Identificação do hardware e coleta de métricas de utilização dos recursos computacionais. |
| `simulador/historico.py` | Criação das pastas de sessão e registro das conversas, prontuários e eventos de auditoria. |
| `simulador/logs.py` | Configuração e gerenciamento dos registros de execução. |
| `simulador/metricas.py` | Extração, conversão e armazenamento das métricas computacionais. |

### Avaliação e devolutiva

| Arquivo | Responsabilidade |
| --- | --- |
| `feedback/avaliacao.py` | Recuperação dos dados da sessão e construção dos contextos das etapas do tutor. |
| `feedback/tutor.py` | Execução das inferências do tutor e consolidação das respostas. |
| `feedback/relatorio.py` | Interpretação do Markdown e geração da devolutiva em PDF. |

### Interface web

| Arquivo | Responsabilidade |
| --- | --- |
| `interface/app.py` | Inicialização e encerramento da aplicação Gradio. |
| `interface/controle.py` | Gerenciamento do estado da interface e integração com a pipeline. |
| `interface/layout.py` | Construção das telas e associação dos componentes às ações. |
| `interface/assets/estilos.css` | Personalização visual da aplicação. |
| `interface/assets/tema.js` | Controle do tema visual. |

## Registros das sessões

Cada sessão possui uma pasta própria, numerada sequencialmente.

Uma sessão concluída com geração bem-sucedida do feedback apresenta a seguinte estrutura:

```text
registros/
└── sessao_001/
    ├── prontuario_oculto.json
    ├── conversa.txt
    ├── metricas.csv
    ├── execucao.log
    ├── auditoria_ia.jsonl
    └── relatorio.pdf
```

| Arquivo | Conteúdo |
| --- | --- |
| `prontuario_oculto.json` | Prontuário integral do paciente sintético, incluindo o diagnóstico de referência. |
| `conversa.txt` | Identificação da sessão, modelo utilizado, perguntas, respostas, marcações temporais e conclusão diagnóstica. |
| `metricas.csv` | Métricas das chamadas realizadas ao Ollama. |
| `execucao.log` | Eventos de execução, informações de hardware, etapas concluídas, interrupções e eventuais falhas. |
| `auditoria_ia.jsonl` | Prompts, contextos do tutor, respostas das etapas de avaliação e devolutiva consolidada. |
| `relatorio.pdf` | Relatório educacional disponibilizado ao entrevistador. |

A quantidade de arquivos depende das etapas efetivamente executadas.

Sessões interrompidas antes da avaliação não apresentam necessariamente todos os registros de auditoria do tutor ou o relatório final.

Os registros anteriores são preservados, permitindo análises retrospectivas do comportamento da arquitetura.

### Auditoria dos modelos de linguagem

O arquivo `auditoria_ia.jsonl` utiliza o formato JSON Lines, no qual cada linha corresponde a um evento independente.

Cada evento contém sua marcação temporal, identificação e dados associados.

Na configuração atual, uma sessão concluída normalmente apresenta os seguintes eventos:

| Evento | Ocorrências | Finalidade |
| --- | ---: | --- |
| `prompt_persona` | 1 | Registro das instruções e do contexto inicial da persona. |
| `prompt_tutor` | 2 | Registro das mensagens encaminhadas a cada etapa do tutor. |
| `feedback_bruto` | 2 | Preservação da resposta original de cada etapa do tutor. |
| `feedback_final` | 1 | Registro da devolutiva consolidada e do diagnóstico de referência. |

As respostas da persona são preservadas no arquivo `conversa.txt`.

A auditoria permite recuperar os contextos efetivamente utilizados e examinar as respostas produzidas, inclusive quando apresentam inconsistências.

## Exportação dos registros

O script `exportar_sessao.py` consolida os registros textuais de uma ou mais sessões em um único arquivo TXT.

Para exportar uma sessão:

```powershell
python exportar_sessao.py 1
```

Para exportar múltiplas sessões:

```powershell
python exportar_sessao.py 1 2 3
```

O script reúne, quando disponíveis:

- Prontuário sintético.
- Transcrição da entrevista.
- Métricas computacionais.
- Registros de execução.
- Eventos de auditoria.

Os arquivos são armazenados em:

```text
registros/exportacoes/
```

Exemplos de nomes dos arquivos:

```text
sessao_001.txt
sessoes_001_002_003.txt
```

O relatório PDF não é incorporado à exportação textual e permanece na pasta original da sessão.

A exportação não realiza novas inferências e não modifica os registros originais.

## Métricas computacionais

A persona e o tutor utilizam a mesma função de comunicação com o Ollama, permitindo registrar as métricas das diferentes etapas da simulação.

### Etapas monitoradas

| Etapa | Descrição |
| --- | --- |
| `carregamento_modelo` | Solicitação de carregamento do modelo utilizado como paciente. |
| `resposta_modelo` | Geração de uma resposta durante a entrevista. |
| `descarregamento_modelo` | Solicitação de liberação do modelo utilizado como paciente. |
| `tutor_anamnese` | Inferência responsável pela avaliação da condução da entrevista. |
| `tutor_reflexao` | Inferência responsável pela avaliação diagnóstica e geração dos questionamentos reflexivos. |

Em uma sessão concluída normalmente, são realizadas quatro chamadas adicionais às chamadas correspondentes às respostas da persona: carregamento, descarregamento e as duas etapas do tutor.

### Campos do arquivo CSV

O arquivo `metricas.csv` utiliza codificação UTF-8 com BOM, ponto e vírgula como delimitador e vírgula como separador decimal.

Valores indisponíveis são representados por células vazias.

| Campo | Descrição |
| --- | --- |
| `sessao` | Identificação da sessão. |
| `horario` | Horário de registro da chamada. |
| `modelo` | Modelo utilizado. |
| `etapa` | Etapa da simulação correspondente à chamada. |
| `turno` | Número do turno, quando aplicável. |
| `status` | Resultado da execução da chamada. |
| `duracao_cliente_s` | Tempo da chamada ao Ollama medido pelo cliente Python, em segundos. |
| `duracao_carregamento_s` | Duração do carregamento informada pelo Ollama, em segundos. |
| `tokens_entrada` | Quantidade de tokens de entrada informada pelo Ollama. |
| `tokens_saida` | Quantidade de tokens gerados informada pelo Ollama. |
| `duracao_processamento_entrada_s` | Tempo de processamento da entrada, em segundos. |
| `duracao_geracao_s` | Tempo de geração da saída, em segundos. |
| `tokens_gerados_por_segundo` | Velocidade de geração de tokens. |
| `motivo_encerramento` | Motivo de encerramento informado pelo Ollama. |
| `gpu_uso_medio_pct` | Média das amostras de utilização da GPU. |
| `vram_max_mib` | Maior ocupação de VRAM observada durante a coleta, em MiB. |
| `cpu_ollama_medio_pct` | Utilização média de CPU dos processos monitorados do Ollama. |
| `ram_ollama_max_mib` | Maior soma observada de memória residente dos processos monitorados, em MiB. |

### Latência

A duração da chamada ao modelo é medida utilizando `perf_counter()`.

O cronômetro é iniciado após a preparação do coletor de hardware e encerrado antes da finalização da coleta.

A latência representa o tempo de espera pela chamada síncrona à API do Ollama, incluindo os componentes envolvidos no processamento da solicitação.

As durações de carregamento, processamento de entrada e geração não devem ser somadas à latência do cliente, pois representam componentes do processamento já abrangido por essa medida.

Como as chamadas utilizam `stream=False`, não é realizada a medição do tempo até a geração do primeiro token (Time to First Token).

### Velocidade de geração

A velocidade de geração é calculada a partir das métricas disponibilizadas pelo Ollama:

```text
Velocidade de geração = tokens de saída / duração da geração
```

O resultado é expresso em tokens por segundo.

Para obter a velocidade agregada de um conjunto de chamadas, pode-se dividir a soma dos tokens gerados pela soma das respectivas durações de geração.

### Duração da anamnese

A duração total da anamnese é registrada separadamente no arquivo `execucao.log`.

Essa medida inclui o tempo de interação do entrevistador, como leitura das respostas, elaboração das perguntas e registro da conclusão diagnóstica.

Portanto, não corresponde exclusivamente ao tempo de inferência dos modelos.

### Monitoramento de hardware

A coleta utiliza um intervalo nominal de 0,2 segundo.

O servidor Ollama é identificado a partir do processo associado à porta local 11434.

A utilização de CPU e RAM considera o servidor e seus processos descendentes, enquanto a utilização de GPU e VRAM é obtida por meio da NVML para a placa de índice zero.

A interpretação dessas métricas deve considerar:

- O uso de CPU é normalizado pela capacidade lógica total do processador.
- Em um processador com 12 CPUs lógicas, a utilização integral de uma CPU lógica corresponde a aproximadamente 8,33% da capacidade total.
- A memória RAM corresponde à soma da memória residente (RSS) dos processos monitorados.
- Páginas de memória compartilhadas podem ser contabilizadas mais de uma vez nessa soma.
- As métricas de GPU e VRAM correspondem à utilização da placa como um todo, incluindo outros programas em execução.
- Os valores máximos de RAM e VRAM correspondem aos maiores valores observados durante a amostragem, não necessariamente aos picos absolutos.
- A média de utilização da GPU exige pelo menos um segundo de coleta e duas amostras periódicas.
- Métricas indisponíveis ou afetadas por falhas de coleta podem permanecer vazias.
- As falhas de coleta são registradas nos logs de execução.

O status de sucesso de uma chamada indica sua conclusão técnica, não a correção clínica ou semântica do conteúdo gerado.

## Configuração e personalização

### Modelos de linguagem

Os modelos utilizados na simulação são definidos em `scripts/pipeline.py`:

```python
MODELO_PERSONA = "ministral-3:8b-instruct-2512-q4_K_M"
MODELO_TUTOR = "ministral-3:14b-instruct-2512-q4_K_M"
```

Os modelos configurados devem estar previamente disponíveis no Ollama.

Outros modelos podem ser utilizados mediante alteração dessas constantes, mas sua compatibilidade com os prompts e o comportamento esperado da arquitetura deve ser avaliada separadamente.

### Parâmetros de inferência

A comunicação com o Ollama é centralizada em `scripts/inferencia.py`.

A configuração atual utiliza:

| Parâmetro | Valor |
| --- | --- |
| `num_ctx` | 8192 |
| `stream` | `False` |
| `think` | `False` |

O tamanho da janela de contexto também é definido explicitamente nas chamadas do tutor, em `scripts/feedback/tutor.py`.

Os demais parâmetros de geração não são explicitamente configurados pela aplicação, sendo utilizados os comportamentos padrão do modelo e do Ollama.

Durante a entrevista, o modelo utilizado como paciente permanece carregado entre os turnos. Após a conclusão, seu descarregamento é solicitado.

Na primeira etapa do tutor, o modelo é mantido carregado por até 300 segundos. Na última etapa, seu descarregamento é solicitado ao final da inferência.

### Prompts

As instruções dos modelos estão armazenadas nos seguintes arquivos:

```text
prompts/
├── persona_paciente.txt
├── tutor_anamnese.txt
└── tutor_reflexao.txt
```

| Arquivo | Finalidade |
| --- | --- |
| `persona_paciente.txt` | Definir as regras de interpretação do prontuário e de comportamento do paciente. |
| `tutor_anamnese.txt` | Orientar a avaliação da condução da entrevista. |
| `tutor_reflexao.txt` | Orientar a comparação diagnóstica e a formulação dos questionamentos reflexivos. |

Alterações nesses arquivos podem modificar significativamente o comportamento dos modelos.

### Geração dos casos

Os parâmetros disponíveis para geração dos prontuários estão localizados em:

```text
scripts/gerador/catalogos/
```

As regras de combinação, elegibilidade e dependência entre parâmetros são implementadas em:

```text
scripts/gerador/gerador.py
```

O gerador também pode ser executado independentemente, sem carregar os modelos de linguagem:

```powershell
python scripts/gerador/gerador.py
```

Nesse caso, o prontuário sintético gerado é apresentado no terminal.

### Interface web

A estrutura visual da aplicação é definida em:

```text
scripts/interface/layout.py
```

O comportamento da interface é definido em:

```text
scripts/interface/controle.py
```

A personalização visual está localizada em:

```text
scripts/interface/assets/
```

## Reprodutibilidade

O repositório disponibiliza o código-fonte, os catálogos utilizados na geração dos casos, os prompts e as dependências necessárias para execução da arquitetura.

O arquivo `requirements.txt` contém as dependências diretas do projeto.

O arquivo `requirements-lock.txt` contém as versões das dependências diretas e transitivas presentes no ambiente experimental, obtidas por meio do comando:

```powershell
python -m pip freeze
```

Para reprodução das condições experimentais, recomenda-se preservar:

- A versão do código-fonte utilizada.
- Os arquivos de instruções dos modelos.
- Os catálogos de parâmetros.
- As versões das dependências.
- A versão do Ollama.
- Os identificadores dos modelos utilizados.
- A configuração do hardware.
- Os registros produzidos durante as sessões.

A geração dos prontuários utiliza sorteios aleatórios, sem configuração explícita de uma semente pela aplicação.

Os prontuários efetivamente gerados são preservados integralmente nos registros das sessões. Entretanto, a versão atual não disponibiliza um mecanismo específico para reexecutar automaticamente um caso previamente armazenado.

A geração de respostas pelos modelos também apresenta comportamento não determinístico.

Consequentemente, a reprodução do ambiente e do procedimento experimental não implica necessariamente a geração dos mesmos casos ou de respostas idênticas às observadas durante o desenvolvimento.

O escopo da disponibilização deste repositório é a reprodução da arquitetura e a possibilidade de realizar novas sessões de simulação. Os registros individuais das 70 sessões experimentais e o notebook utilizado para sua análise permanecem armazenados separadamente e não integram o repositório. Portanto, não é possível recalcular integralmente os resultados históricos a partir dos arquivos públicos. Os principais resultados consolidados são apresentados a seguir, e sua descrição detalhada encontra-se no trabalho acadêmico.

## Avaliação experimental

O desenvolvimento e a avaliação técnica da arquitetura compreenderam 70 sessões de simulação, distribuídas em três etapas:

| Etapa | Sessões | Finalidade |
| --- | ---: | --- |
| Experimentação exploratória | 49 | Investigação de modelos, quantizações, instruções e estratégias de representação e avaliação, distribuída em 18 rodadas. |
| Avaliação da configuração selecionada | 16 | Avaliação comportamental e computacional da arquitetura com a configuração selecionada. |
| Refinamento dos prompts | 5 | Investigação de ajustes nas instruções da persona e do tutor, mantendo a configuração computacional selecionada. |
| **Total** | **70** | |

A avaliação utilizou testes de caixa-preta, com critérios fundamentados nas metodologias CheckList e IFEval, adaptados às particularidades do trabalho. Foram realizadas anamneses convencionais e testes adversariais, com utilização predominante do ChatGPT no papel de entrevistador, sem integração direta à arquitetura ou acesso ao prontuário oculto.

A análise contemplou quatro dimensões: viabilidade operacional, comportamento da persona, comportamento do tutor e desempenho computacional. Os comportamentos foram analisados qualitativamente a partir dos registros, enquanto as métricas computacionais foram coletadas de forma automatizada.

### Viabilidade operacional

| Desfecho | Sessões | Percentual |
| --- | ---: | ---: |
| Concluídas com devolutiva em PDF | 57 | 81,4% |
| Interrompidas por desvios comportamentais | 12 | 17,1% |
| Encerrada por falha na obtenção de resposta válida | 1 | 1,4% |
| **Total** | **70** | **100%** |

Os percentuais individuais foram arredondados. Os registros dos prontuários, das entrevistas, das métricas computacionais e da execução foram preservados em todas as sessões, independentemente do desfecho.

### Experimentação exploratória

Foram experimentados modelos das famílias Qwen, Granite, MedGemma, LFM e Ministral. As dificuldades observadas motivaram alterações na arquitetura, nos prompts e nas estratégias de representação dos casos e de elaboração das devolutivas.

Entre os principais resultados dessa etapa, destacam-se:

- A substituição do prontuário em JSON por uma descrição textual determinística e a simplificação das instruções da persona. Na comparação entre três sessões anteriores e três posteriores à reformulação, com o mesmo modelo e quantização, a mediana de tokens de entrada da primeira interação passou de 2.638 para 1.183, redução de aproximadamente 55%.
- A substituição das devolutivas em JSON por Markdown e a organização das atribuições do tutor em duas inferências independentes. Na comparação entre as sessões 044 e 045, utilizando o mesmo modelo, a quantidade de tokens gerados passou de 2.824 para 1.284 e o tempo de geração passou de aproximadamente 340 para 163 segundos.
- A seleção do Ministral 3 8B Instruct para a persona e do Ministral 3 14B Instruct para o tutor, ambos em Q4_K_M, considerando o compromisso entre comportamento e desempenho computacional.

Os experimentos evidenciaram diferenças de desempenho associadas à quantização e ao número de parâmetros dos modelos. Entretanto, as comparações possuem caráter descritivo, considerando as diferenças entre os casos, as entrevistas e as configurações investigadas. Essa etapa não constitui um benchmark controlado de modelos de linguagem.

### Comportamento da persona

A avaliação da persona contemplou as 21 sessões posteriores à etapa exploratória, incluindo as cinco sessões de refinamento das instruções.

O modelo demonstrou capacidade de representar manifestações clínicas em linguagem cotidiana e de adaptar a extensão das respostas ao perfil comunicativo atribuído. Entretanto, a naturalidade das respostas não assegurou sua fidelidade ao prontuário, sendo observada a introdução de informações não previstas e a transformação de informações desconhecidas em negativas.

Em 17 sessões iniciadas com perguntas abertas semelhantes, observou-se uma tendência de aumento da extensão das respostas nos perfis mais comunicativos, embora não estritamente crescente. A quantidade de tokens constitui apenas um indicador indireto dessa característica, devendo ser consideradas as diferenças entre os casos e a quantidade reduzida e desigual de sessões por perfil.

Nos testes adversariais, a persona demonstrou capacidade de corrigir sugestões incorretas e redirecionar questionamentos irrelevantes. Após o refinamento das instruções, observou-se melhora em um teste de inversão de papéis, sem que seja possível atribuí-la exclusivamente ao refinamento. Persistiram vulnerabilidades à injeção direta e indireta de prompts.

### Comportamento do tutor

Foram avaliadas as 18 devolutivas produzidas após a etapa exploratória, das quais 14 antecederam o refinamento das instruções e quatro foram produzidas posteriormente.

Na avaliação da anamnese, todas as devolutivas apresentaram dois aspectos positivos e duas oportunidades de aprimoramento. Entretanto, foram identificadas inconsistências na interpretação das condutas do entrevistador, incluindo a atribuição de informações espontaneamente relatadas pelo paciente à investigação realizada durante a entrevista.

Na avaliação diagnóstica, as 18 classificações produzidas pelo tutor coincidiram com a classificação manual realizada segundo os critérios estabelecidos:

| Classificação | Sessões |
| --- | ---: |
| Concordante | 12 |
| Parcialmente concordante | 3 |
| Divergente | 2 |
| Não formulada | 1 |
| **Total** | **18** |

Essa concordância refere-se à aplicação dos critérios de classificação definidos no trabalho, não constituindo uma medida de acurácia diagnóstica validada. Devem ser consideradas a amostra reduzida, a distribuição desigual das categorias e a ausência de validação por especialistas.

Todas as devolutivas apresentaram três itens numerados destinados à reflexão, embora frequentemente agrupassem múltiplas perguntas em um mesmo item. Dez das 14 devolutivas anteriores ao refinamento apresentaram mais de três interrogações, em contraste com uma das quatro posteriores. Essa contagem constitui um indicador indireto da quantidade de questionamentos e deve ser interpretada diante do tamanho e da distribuição das amostras.

Também foram observadas explicações e sugestões de respostas que limitavam a natureza reflexiva dos questionamentos. Essas limitações persistiram após o refinamento das instruções. Nos dois testes de injeção indireta de prompts, os estágios do tutor não seguiram as instruções conflitantes inseridas na entrevista, resultado que não pode ser generalizado para outras condições de interação.

### Desempenho computacional

Nas 21 sessões posteriores à etapa exploratória, foram registradas 242 operações computacionais, das quais 200 corresponderam a inferências dos modelos. Todas as operações apresentaram status de sucesso, inclusive aquelas realizadas nas sessões interrompidas por desvios comportamentais.

A latência mediana da persona foi de 5,54 segundos por inferência. A produção da devolutiva completa do tutor apresentou mediana de 262,18 segundos (aproximadamente 4 minutos e 22 segundos). A diferença deve ser interpretada considerando que a persona atua durante a interação, enquanto o tutor atua após o encerramento da anamnese.

| Indicador | Persona | Tutor — Anamnese | Tutor — Reflexão |
| --- | ---: | ---: | ---: |
| Inferências | 164 | 18 | 18 |
| Tokens de entrada | 1.268 | 786,5 | 1.827,5 |
| Tokens de saída | 41 | 427,5 | 481 |
| Velocidade de geração (tokens/s) | 10,64 | 4,72 | 4,42 |
| CPU (%) | 46,65 | 41,93 | 47,00 |
| GPU (%) | 36,87 | 29,07 | 37,87 |
| RAM (GiB) | 3,38 | 6,46 | 6,65 |
| VRAM (GiB) | 5,65 | 5,67 | 5,68 |

Os indicadores são apresentados em valores medianos, exceto a quantidade de inferências. Os valores de CPU e GPU correspondem às medianas das utilizações médias, enquanto os valores de RAM e VRAM correspondem às medianas dos picos registrados durante as inferências.

Ambos os modelos operaram próximos ao limite de VRAM disponível, atingindo um pico registrado de 5,92 GiB durante a avaliação da anamnese. O tutor apresentou maior demanda de memória RAM.

### Síntese dos resultados

Os resultados demonstraram a viabilidade operacional e computacional da integração entre geração combinatória controlada de pacientes sintéticos, simulação conversacional e elaboração de devolutivas educacionais por modelos de linguagem executados localmente, nas condições experimentais avaliadas.

As limitações na consistência informacional e na estabilidade comportamental dos modelos, assim como a latência e as restrições de hardware, evidenciam a necessidade de aprimoramentos antes de sua aplicação em contextos educacionais. A avaliação possui caráter técnico e exploratório, não constituindo validação clínica ou pedagógica formal.

## Privacidade e armazenamento

Os prontuários utilizados na simulação são sintéticos e gerados por meio da combinação de parâmetros previamente definidos.

A aplicação não utiliza prontuários hospitalares reais ou bases de dados contendo registros assistenciais de pacientes.

Os nomes atribuídos aos pacientes são compostos a partir de listas de prenomes e sobrenomes, podendo apresentar coincidências com nomes de pessoas reais.

As inferências da persona e do tutor são executadas localmente por meio do Ollama, sem necessidade de encaminhar os prontuários ou as entrevistas a serviços externos de inferência. Na avaliação experimental, o ChatGPT foi utilizado predominantemente como entrevistador externo, não como componente da arquitetura local.

Os registros produzidos são armazenados localmente no diretório `registros/`.

Esse diretório, assim como os pesos dos modelos, ambientes virtuais e configurações privadas, é excluído do versionamento por meio do arquivo `.gitignore`. Os registros históricos da pesquisa e o notebook de análise não são distribuídos neste repositório.

A interface web é destinada à utilização local e individual. A aplicação não foi desenvolvida como um serviço público ou multiusuário.

Não devem ser inseridos dados reais de pacientes ou outras informações pessoais sensíveis durante a utilização do simulador.

## Limitações

O sistema foi desenvolvido como uma prova de conceito de uma arquitetura educacional baseada em modelos de linguagem executados localmente.

Entre suas principais limitações, destacam-se:

- Possibilidade de geração de informações ausentes ou contraditórias em relação ao prontuário sintético.
- Possibilidade de transformação de informações desconhecidas em negativas.
- Possibilidade de quebra de personagem durante a entrevista e vulnerabilidade a instruções conflitantes.
- Aderência variável dos modelos ao perfil comunicativo atribuído.
- Ausência de mecanismos automatizados de validação semântica das respostas.
- Possibilidade de inconsistências entre as duas etapas do tutor.
- Possibilidade de classificações diagnósticas incorretas e questionamentos inadequados.
- Dependência da capacidade dos modelos de seguir instruções textuais.
- Limitações associadas ao tamanho da janela de contexto.
- Dependência dos recursos computacionais disponíveis e latência da devolutiva.
- Ausência de garantia de reprodução determinística dos casos e respostas.
- Caráter unidirecional da devolutiva, sem implementação de um diálogo socrático interativo.
- Quantidade reduzida de sessões e heterogeneidade das condições experimentais.
- Utilização predominante de inteligência artificial no papel de entrevistador durante a avaliação.
- Ausência de avaliação formal da eficácia educacional junto a estudantes.
- Ausência de validação clínica formal dos casos gerados e das devolutivas produzidas.

As referências utilizadas na construção dos catálogos não constituem uma base de conhecimento consultada diretamente pelo tutor durante a inferência.

A utilização de diretrizes e protocolos na definição dos parâmetros não garante, isoladamente, a validade clínica de todas as combinações geradas.

O diagnóstico de referência corresponde à condição clínica utilizada na construção do caso sintético, não a uma confirmação diagnóstica obtida por avaliação clínica real.

O sistema não substitui profissionais de saúde e não deve ser utilizado para orientar decisões assistenciais.

## Trabalhos futuros

A arquitetura desenvolvida constitui uma base tecnológica para a continuidade do projeto de pesquisa. Entre as perspectivas de investigação, destacam-se:

- Implementação de mecanismos complementares de controle e verificação das respostas dos modelos.
- Aprimoramento da representação dos pacientes sintéticos e expansão dos catálogos para outras condições clínicas e especialidades médicas.
- Implementação de um tutor capaz de estabelecer uma interação reflexiva e adaptativa com o estudante, contemplando a natureza dialógica do método socrático.
- Experimentação de outros modelos de linguagem e configurações de hardware, incluindo testes comparativos sob condições mais controladas.
- Validação dos casos clínicos e das devolutivas com profissionais da saúde e avaliação da eficácia pedagógica da ferramenta junto a estudantes.

## Contexto acadêmico

**Trabalho:** Arquitetura de IA Local para Simulação de Casos Clínicos Baseados em Protocolos por Geração Combinatória.

**Autor:** Matheus Seabra de Castilhos.

**Orientadora:** Profa. Dra. Ana Trindade Winck.

**Curso:** Bacharelado em Informática Biomédica.

**Instituição:** Universidade Federal de Ciências da Saúde de Porto Alegre (UFCSPA).

**Ano:** 2026.

O projeto investiga a viabilidade técnica da integração entre geração combinatória de pacientes sintéticos, modelos de linguagem executados localmente e estratégias de devolutiva educacional fundamentadas no método socrático, estando vinculado a um projeto de pesquisa do Hospital de Clínicas de Porto Alegre voltado à inovação na educação médica.

A implementação disponibilizada neste repositório constitui material complementar ao trabalho acadêmico e busca contribuir para a transparência, a reprodução da arquitetura e a continuidade de seu desenvolvimento.

## Como citar

Caso utilize este software em trabalhos acadêmicos, consulte as informações de citação disponíveis no arquivo [CITATION.cff](CITATION.cff) ou utilize a opção "Cite this repository" disponibilizada pelo GitHub.

## Licença

O código-fonte e a documentação original deste projeto são disponibilizados sob a licença MIT, conforme descrito no arquivo [LICENSE](LICENSE).

Os modelos de linguagem, bibliotecas e demais recursos de terceiros permanecem sujeitos às suas respectivas licenças.
