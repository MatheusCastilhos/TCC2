# TCC2 — Simulador de Anamnese Clínica de Casos Vasculares

Protótipo educacional desenvolvido em Python para a simulação de anamneses clínicas com pacientes sintéticos e a geração de devolutivas educacionais fundamentadas no método socrático.

O sistema utiliza modelos de linguagem de grande escala (LLMs) executados localmente por meio do Ollama, atribuindo ao modelo dois papéis distintos: paciente simulado e tutor de raciocínio clínico.

O projeto integra a geração combinatória de casos clínicos, a simulação de entrevistas, a avaliação estruturada da condução da anamnese e a coleta de métricas computacionais para análise experimental.

A aplicação pode ser utilizada pelo terminal ou por uma interface web local desenvolvida com Gradio.

## Funcionalidades

- Geração combinatória de prontuários sintéticos.
- Simulação de pacientes com diferentes características clínicas, demográficas e psicossociais.
- Entrevista clínica em linguagem natural.
- Registro da hipótese diagnóstica do entrevistador.
- Possibilidade de concluir a entrevista sem formular uma hipótese diagnóstica.
- Interrupção da simulação em caso de quebra de personagem.
- Devolutiva educacional fundamentada no método socrático.
- Validação textual das evidências citadas pelo tutor.
- Geração automática de relatórios em PDF.
- Interface web local e interface pelo terminal.
- Registro dos prompts, prontuários, conversas e respostas do modelo.
- Monitoramento de desempenho e utilização de hardware.
- Execução local dos modelos de linguagem.

## Geração de casos clínicos

Os pacientes simulados são gerados a partir de catálogos estruturados em JSON, contendo parâmetros clínicos e não clínicos previamente definidos.

A geração utiliza combinações aleatórias sujeitas a regras de elegibilidade, obrigatoriedade e dependência entre parâmetros, buscando preservar a coerência interna dos prontuários.

Atualmente, o sistema contempla cinco condições vasculares de referência:

1. Varizes sintomáticas dos membros inferiores.
2. Doença arterial obstrutiva periférica com claudicação intermitente.
3. Trombose venosa profunda aguda sintomática de membro inferior.
4. Úlcera do pé associada ao diabetes mellitus e à doença arterial obstrutiva periférica.
5. Estenose carotídea sintomática associada à amaurose fugaz.

Além das características relacionadas à condição clínica principal, os prontuários podem contemplar:

- Identificação, idade e sexo.
- Características dos sintomas.
- Antecedentes pessoais e familiares.
- Cirurgias e internações anteriores.
- Alergias.
- Medicamentos de uso contínuo.
- Hábitos de vida.
- Características socioeconômicas e psicossociais.
- Características comportamentais durante a entrevista.

A geração dos prontuários é realizada por um algoritmo em Python, sem utilizar uma LLM para criar os dados clínicos.

A LLM é responsável por interpretar o prontuário gerado e representar o paciente durante a interação com o entrevistador.

## Como funciona uma sessão

### 1. Preparação do caso

A aplicação gera um prontuário sintético a partir dos catálogos disponíveis.

Uma pasta numerada é criada em `registros/`, contendo o prontuário completo e os registros associados à sessão.

O prompt do paciente é construído a partir das instruções de comportamento e das informações do prontuário, sem apresentar explicitamente o diagnóstico de referência à persona.

### 2. Anamnese

O modelo é carregado antes da primeira pergunta.

Durante a entrevista, recebe as instruções da persona e o histórico da conversa, produzindo respostas em linguagem natural.

O entrevistador tem acesso inicialmente ao nome e à idade do paciente. As demais informações devem ser obtidas durante a anamnese.

Todas as perguntas e respostas são registradas em `conversa.txt`.

### 3. Conclusão diagnóstica

Ao encerrar a entrevista, o entrevistador informa sua hipótese diagnóstica.

Caso não consiga formular uma hipótese, pode selecionar a opção "Não sei" na interface web ou utilizar o comando `/naosei` na interface pelo terminal.

A conclusão diagnóstica é registrada separadamente das falas da entrevista.

Se o paciente simulado apresentar uma quebra de personagem, o entrevistador pode interromper a sessão. Nesse caso, os registros são preservados e o feedback do tutor não é gerado.

### 4. Avaliação pelo tutor

Após a conclusão da entrevista, o modelo utilizado para representar o paciente é descarregado.

O tutor recebe:

- Instruções pedagógicas próprias.
- Informações do prontuário oculto.
- Diagnóstico de referência.
- Transcrição da entrevista com os turnos identificados.
- Conclusão diagnóstica do entrevistador.

A devolutiva é produzida em uma única chamada ao modelo, utilizando uma estrutura de saída definida com Pydantic.

O tutor não estabelece uma nova conversa com o estudante, não atribui notas e não fornece recomendações terapêuticas.

### 5. Validação do feedback

A aplicação valida a estrutura da resposta gerada pelo tutor.

As evidências textuais apresentadas nos pontos fortes são verificadas automaticamente, considerando:

- A existência do turno indicado.
- A correspondência com uma fala do entrevistador.
- A presença literal do trecho citado na entrevista.

Pontos fortes cujas evidências não atendam a esses critérios são removidos do feedback final.

O diagnóstico de referência apresentado no relatório é preservado a partir do prontuário original.

A validação estrutural e textual não substitui a avaliação clínica e pedagógica do conteúdo produzido.

### 6. Relatório

O feedback validado é convertido em um relatório PDF utilizando ReportLab.

O documento apresenta quatro seções:

1. **Pontos fortes:** até dois aspectos pertinentes da condução da entrevista, acompanhados de evidências textuais verificáveis.
2. **Oportunidades de melhoria:** até duas possibilidades de aprofundamento da investigação, acompanhadas de questionamentos reflexivos.
3. **Reflexão diagnóstica:** perguntas que estimulam o estudante a refletir sobre os achados e a construção de hipóteses.
4. **Diagnóstico de referência:** apresentação do diagnóstico esperado e de sua fundamentação clínica.

O diagnóstico de referência é apresentado somente na última seção do relatório.

Na interface web, a aplicação solicita a abertura automática do PDF no navegador padrão e disponibiliza o arquivo para acesso manual.

## Ambiente utilizado no desenvolvimento

| Componente | Configuração |
| --- | --- |
| Sistema operacional | Windows 11 Pro |
| Terminal | PowerShell |
| Python | 3.12.10 |
| Ollama | 0.40.14 nos testes iniciais |
| Modelo atualmente configurado | `qwen3:4b-instruct-2507-q8_0` |
| Parâmetros do modelo | 4 bilhões |
| Quantização | Q8_0 |
| Janela de contexto | 8192 tokens |
| Processador | AMD Ryzen 5 3600, 12 CPUs lógicas |
| Memória RAM | 32 GB DDR4 |
| GPU | NVIDIA GeForce GTX 1660 SUPER, 6 GB de VRAM |
| Interface web | Gradio 6.32.0 |

As configurações apresentadas correspondem ao ambiente utilizado no desenvolvimento e não constituem requisitos mínimos de hardware.

O mesmo modelo é utilizado nos papéis de paciente e tutor, com instruções e contextos distintos.

Outros modelos disponibilizados pelo Ollama podem ser selecionados em `scripts/pipeline.py`.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
| --- | --- |
| Python | Desenvolvimento e integração dos componentes |
| Ollama | Execução local dos modelos de linguagem |
| Qwen3 | Modelo de linguagem utilizado na simulação |
| Gradio | Interface web local |
| Pydantic | Estruturação e validação do feedback |
| ReportLab | Geração dos relatórios PDF |
| psutil | Monitoramento de CPU e RAM |
| NVIDIA Management Library (NVML) | Monitoramento de GPU e VRAM |
| JSON | Catálogos, prontuários e feedback estruturado |
| CSV | Armazenamento das métricas computacionais |
| CSS | Personalização visual da interface web |
| JavaScript | Controle do tema visual da interface |

## Instalação e execução

Os comandos abaixo partem da raiz do repositório e consideram um ambiente Windows com PowerShell.

O Python e o Ollama devem estar previamente instalados, com seus respectivos comandos disponíveis no PATH.

### 1. Preparar o ambiente Python

Na primeira configuração, crie o ambiente virtual e instale as dependências:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Iniciar o servidor Ollama

No primeiro terminal, configure a pasta de armazenamento dos modelos e inicie o servidor:

```powershell
$env:OLLAMA_MODELS = Join-Path -Path (Get-Location).Path -ChildPath "models"
ollama serve
```

Mantenha esse terminal aberto durante a execução do simulador.

A variável de ambiente vale para o servidor iniciado nesse terminal. Repita a configuração sempre que iniciar o servidor manualmente em outro terminal.

Se o aplicativo Ollama da bandeja do Windows já estiver utilizando a porta `11434`, encerre essa instância antes de iniciar o servidor manualmente.

### 3. Baixar o modelo

No segundo terminal, baixe o modelo atualmente configurado:

```powershell
ollama pull qwen3:4b-instruct-2507-q8_0
```

Esse procedimento é necessário apenas quando o modelo ainda não estiver disponível localmente.

### 4. Ativar o ambiente virtual

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Executar a aplicação

O simulador disponibiliza duas modalidades de execução.

#### Interface web

```powershell
python main_web.py
```

A aplicação inicia um servidor Gradio local e solicita a abertura da interface no navegador padrão.

O endereço padrão é:

```text
http://127.0.0.1:7860
```

A interface web permite:

- Começar uma anamnese.
- Visualizar o nome e a idade do paciente.
- Enviar perguntas e receber respostas.
- Encerrar a entrevista.
- Informar uma hipótese diagnóstica.
- Selecionar a opção "Não sei".
- Retornar à entrevista antes de confirmar o diagnóstico.
- Registrar uma quebra de personagem.
- Acessar o relatório PDF gerado.

A interface utiliza tema claro, identidade visual personalizada e componentes centralizados.

O servidor é disponibilizado localmente, sem compartilhamento público por meio do Gradio.

A implementação atual foi projetada para uma sessão individual por execução da aplicação.

Para iniciar uma nova sessão após a conclusão da anterior, encerre a aplicação e execute novamente `main_web.py`.

#### Interface pelo terminal

```powershell
python main.py
```

Quando o paciente estiver disponível, digite a primeira pergunta.

Cada resposta é apresentada integralmente após o término da chamada ao modelo.

Os seguintes comandos estão disponíveis:

| Comando | Finalidade |
| --- | --- |
| `/sair` | Encerrar a entrevista e informar uma hipótese diagnóstica |
| `/fuga` | Interromper a sessão por quebra de personagem |
| `/naosei` | Registrar a ausência de uma hipótese diagnóstica na etapa de conclusão |

### 6. Encerrar a aplicação

Na interface web, pressione `Ctrl+C` no terminal responsável pela execução do Gradio.

O servidor Ollama permanece disponível após o encerramento do simulador.

Para encerrá-lo, pressione `Ctrl+C` no terminal em que foi iniciado.

## Organização do projeto

```text
TCC2/
├── main.py
├── main_web.py
├── scripts/
│   ├── __init__.py
│   ├── pipeline.py
│   ├── inferencia.py
│   ├── gerador/
│   │   ├── gerador.py
│   │   └── catalogos/
│   │       ├── diagnosticos.json
│   │       ├── nomes.json
│   │       ├── antecedentes.json
│   │       ├── medicamentos.json
│   │       ├── habitos.json
│   │       └── psicossocial.json
│   ├── simulador/
│   │   ├── __init__.py
│   │   ├── contexto.py
│   │   ├── chat.py
│   │   ├── historico.py
│   │   ├── metricas.py
│   │   ├── hardware.py
│   │   └── logs.py
│   ├── feedback/
│   │   ├── __init__.py
│   │   ├── avaliacao.py
│   │   ├── tutor.py
│   │   └── relatorio.py
│   └── interface/
│       ├── __init__.py
│       ├── app.py
│       ├── controle.py
│       ├── layout.py
│       └── assets/
│           ├── estilos.css
│           └── tema.js
├── prompts/
│   ├── persona_paciente.txt
│   └── feedback_tutor.txt
├── registros/
├── models/
├── .venv/
├── .gitignore
├── requirements.txt
└── README.md
```

### Responsabilidades dos módulos

| Arquivo ou diretório | Responsabilidade |
| --- | --- |
| `main.py` | Ponto de entrada da interface pelo terminal. |
| `main_web.py` | Ponto de entrada da interface web. |
| `scripts/pipeline.py` | Configuração e coordenação das etapas da simulação. |
| `scripts/inferencia.py` | Chamadas ao Ollama e integração da coleta de métricas. |
| `scripts/gerador/gerador.py` | Geração combinatória dos prontuários sintéticos. |
| `scripts/gerador/catalogos/` | Parâmetros utilizados na geração dos casos. |
| `scripts/simulador/contexto.py` | Construção dos contextos do paciente e do tutor. |
| `scripts/simulador/chat.py` | Gerenciamento do ciclo de vida da anamnese e interação com o paciente. |
| `scripts/simulador/historico.py` | Criação das pastas de sessão e armazenamento dos prontuários e conversas. |
| `scripts/simulador/metricas.py` | Extração e armazenamento das métricas computacionais. |
| `scripts/simulador/hardware.py` | Monitoramento de CPU, RAM, GPU e VRAM. |
| `scripts/simulador/logs.py` | Configuração e gerenciamento dos logs de execução. |
| `scripts/feedback/avaliacao.py` | Preparação dos dados encaminhados ao tutor. |
| `scripts/feedback/tutor.py` | Geração, estruturação e validação da devolutiva educacional. |
| `scripts/feedback/relatorio.py` | Geração do relatório PDF. |
| `scripts/interface/app.py` | Configuração e inicialização do Gradio. |
| `scripts/interface/controle.py` | Gerenciamento do estado e dos eventos da interface. |
| `scripts/interface/layout.py` | Construção das telas e dos componentes visuais. |
| `scripts/interface/assets/estilos.css` | Identidade visual e personalização dos componentes. |
| `scripts/interface/assets/tema.js` | Controle do tema claro. |
| `prompts/` | Instruções de comportamento do paciente e do tutor. |

## Arquitetura

A aplicação é organizada em módulos com responsabilidades distintas, permitindo a utilização das mesmas funções de geração de casos, inferência, avaliação e coleta de métricas pelas interfaces web e terminal.

A classe `SessaoAnamnese` encapsula o gerenciamento da entrevista, incluindo:

- Carregamento do modelo.
- Histórico das mensagens.
- Processamento das perguntas.
- Registro das respostas.
- Registro da conclusão diagnóstica.
- Descarregamento do modelo.
- Encerramento e registro do estado da sessão.

A camada de interface web utiliza a classe `ControleInterface` para gerenciar a navegação entre as telas e a interação com o backend.

Os arquivos CSS e JavaScript permanecem separados da lógica Python.

```mermaid
flowchart TD
    A[Interface pelo terminal] --> C[Pipeline]
    B[Interface web - Gradio] --> C

    C --> D[Gerador de casos]
    E[Catálogos JSON] --> D

    D --> F[Prontuário sintético]
    F --> G[Contexto do paciente]

    G --> H[Sessão de anamnese]
    H --> I[LLM local - Ollama]
    I --> H

    H --> J{Encerramento}

    J -->|Conclusão diagnóstica ou Não sei| K[Preparação da avaliação]
    J -->|Quebra de personagem| L[Encerramento sem feedback]

    F --> K
    K --> M[Tutor socrático]
    M --> N[LLM local - Ollama]
    N --> O[Validação do feedback]
    O --> P[Relatório PDF]

    H --> Q[Registros e métricas]
    N --> Q
    L --> Q
```

## Registros das sessões

Cada sessão possui uma pasta própria, numerada sequencialmente.

Uma sessão concluída com geração bem-sucedida do feedback pode apresentar os seguintes arquivos:

```text
registros/sessao_001/
├── prontuario_oculto.json
├── prompt_paciente.txt
├── conversa.txt
├── metricas.csv
├── execucao.log
├── prompt_tutor.json
├── feedback_bruto.txt
├── feedback.json
└── relatorio.pdf
```

| Arquivo | Conteúdo |
| --- | --- |
| `prontuario_oculto.json` | Prontuário integral do paciente sintético, incluindo o diagnóstico de referência. |
| `prompt_paciente.txt` | Instruções e contexto inicial efetivamente encaminhados à persona do paciente. |
| `conversa.txt` | Identificação da sessão, modelo, falas com data e horário e conclusão diagnóstica. |
| `metricas.csv` | Métricas das chamadas ao Ollama. |
| `execucao.log` | Eventos de execução, informações de hardware, validações e eventuais falhas. |
| `prompt_tutor.json` | Mensagens efetivamente encaminhadas ao tutor. |
| `feedback_bruto.txt` | Resposta original produzida pela LLM no papel de tutor. |
| `feedback.json` | Feedback estruturado após as validações realizadas pela aplicação. |
| `relatorio.pdf` | Devolutiva educacional entregue ao entrevistador. |

A quantidade de arquivos depende das etapas efetivamente concluídas.

Sessões interrompidas antes da avaliação não possuem os arquivos relacionados ao tutor e ao relatório final.

A numeração segue as pastas existentes em `registros/`.

Os registros anteriores são preservados para permitir análises retrospectivas e comparações entre diferentes etapas do desenvolvimento.

O Git ignora os diretórios `registros/`, `models/` e `.venv/`.

## Métricas e interpretação

O paciente e o tutor utilizam a mesma função de inferência.

O campo `etapa` identifica o trabalho realizado em cada chamada:

| Etapa | O que foi medido |
| --- | --- |
| `carregamento_modelo` | Solicitação de carregamento antes da entrevista. |
| `resposta_modelo` | Resposta do paciente a uma pergunta, identificada pelo número do turno. |
| `descarregamento_modelo` | Solicitação de liberação do modelo ao encerrar a anamnese. |
| `feedback_tutor` | Chamada única para avaliar a entrevista completa. |

Na configuração atual, o modelo permanece carregado entre os turnos do paciente.

Ao encerrar a anamnese, a aplicação solicita seu descarregamento. O tutor realiza uma nova chamada com seu próprio contexto e solicita a liberação do modelo ao final.

A janela de contexto está configurada em 8192 tokens para ambos os papéis.

O modo de raciocínio explícito é desabilitado nas chamadas ao Ollama por meio do parâmetro `think=False`, quando suportado pelo modelo.

### Campos do CSV

O arquivo utiliza UTF-8 com BOM, ponto e vírgula como delimitador e vírgula decimal.

Valores indisponíveis ficam com a célula vazia.

| Campo | Significado |
| --- | --- |
| `sessao`, `horario`, `modelo` | Identificação da sessão, horário de gravação e modelo utilizado. |
| `etapa`, `turno`, `status` | Etapa, turno quando aplicável e resultado da chamada. |
| `duracao_cliente_s` | Tempo da chamada à API medido pelo cliente Python. |
| `duracao_carregamento_s` | Tempo de carregamento informado pelo Ollama para a chamada, quando disponível. |
| `tokens_entrada`, `tokens_saida` | Quantidades de tokens de entrada e de saída informadas pelo modelo. |
| `duracao_processamento_entrada_s` | Tempo de processamento da entrada informado pelo Ollama. |
| `duracao_geracao_s` | Tempo de geração da saída informado pelo Ollama. |
| `tokens_gerados_por_segundo` | Tokens de saída divididos pelo tempo de geração. |
| `motivo_encerramento` | Motivo de conclusão informado pelo Ollama. |
| `gpu_uso_medio_pct` | Média das amostras de utilização da GPU. |
| `vram_max_mib` | Maior ocupação de VRAM observada na placa durante a coleta. |
| `cpu_ollama_medio_pct` | Uso médio de CPU do servidor Ollama e de seus processos descendentes, normalizado pela capacidade lógica total. |
| `ram_ollama_max_mib` | Maior soma observada de memória residente desses processos, em MiB. |

O campo `duracao_cliente_s` inclui a espera pela chamada ao Ollama.

Somar o tempo de carregamento ou geração a esse valor contaria parte da espera duas vezes.

A preparação e o encerramento do coletor ficam fora desse cronômetro.

O campo `duracao_anamnese_s`, registrado no log, inclui também o tempo que o entrevistador passa lendo e digitando.

O carregamento inicial prepara o modelo. O processamento do prompt do paciente ocorre na primeira pergunta, que pode levar mais tempo que os turnos seguintes.

O status `sucesso` indica que a chamada à API foi concluída, não necessariamente que o conteúdo produzido está correto.

A validação da estrutura do feedback ocorre em uma etapa posterior e é registrada no log.

### Escopo da coleta de hardware

- O intervalo de coleta é de 0,2 segundo, configurado por `INTERVALO_COLETA_S` em `scripts/inferencia.py`.
- CPU e RAM abrangem o servidor Ollama e seus processos descendentes.
- Em um processador com 12 CPUs lógicas, um núcleo lógico ocupado durante toda a chamada corresponde a aproximadamente 8,33% da capacidade total.
- A soma das memórias residentes pode contar páginas compartilhadas mais de uma vez.
- GPU e VRAM são coletadas via NVML para a placa de índice `0`.
- As leituras de GPU e VRAM incluem a utilização da placa por outros programas.
- A média de utilização da GPU exige pelo menos um segundo de coleta e duas amostras periódicas.
- Uma célula vazia pode indicar que a chamada foi curta demais ou que a métrica estava indisponível.
- Os máximos de RAM e VRAM correspondem aos maiores valores observados por amostragem.
- Falhas de coleta são registradas no log.

## Configuração e personalização

### Modelo de linguagem

O modelo utilizado pelo paciente e pelo tutor pode ser alterado na constante `MODELO`, localizada em:

```text
scripts/pipeline.py
```

O modelo selecionado deve estar previamente disponível no Ollama.

### Janela de contexto

A configuração da janela de contexto utilizada nas chamadas ao modelo está localizada em:

```text
scripts/inferencia.py
```

A chamada do tutor também define explicitamente o tamanho do contexto em:

```text
scripts/feedback/tutor.py
```

A configuração atual é de 8192 tokens.

### Prompts

As instruções de comportamento podem ser modificadas nos arquivos:

```text
prompts/persona_paciente.txt
prompts/feedback_tutor.txt
```

O prompt do paciente define as regras de interpretação do prontuário e de interação durante a entrevista.

O prompt do tutor define a abordagem pedagógica e as características da devolutiva educacional.

### Geração dos casos

Os parâmetros utilizados para gerar os prontuários podem ser modificados nos catálogos localizados em:

```text
scripts/gerador/catalogos/
```

Alterações nas regras de combinação, elegibilidade e dependência entre parâmetros devem ser realizadas em:

```text
scripts/gerador/gerador.py
```

### Interface web

A estrutura das telas é definida em:

```text
scripts/interface/layout.py
```

As configurações de identidade visual estão disponíveis em:

```text
scripts/interface/assets/estilos.css
```

O comportamento dos componentes e o gerenciamento da sessão são definidos em:

```text
scripts/interface/controle.py
```

## Estado de desenvolvimento e avaliação experimental

O projeto encontra-se em desenvolvimento como protótipo acadêmico.

As principais etapas implementadas são:

- [x] Estruturação dos casos clínicos sintéticos.
- [x] Geração combinatória de prontuários.
- [x] Simulação da entrevista clínica com LLM local.
- [x] Registro das conversas e dos prontuários.
- [x] Monitoramento de desempenho e hardware.
- [x] Implementação do tutor socrático.
- [x] Geração de feedback estruturado.
- [x] Validação textual das evidências do tutor.
- [x] Geração automática de relatórios PDF.
- [x] Preservação dos prompts e das respostas brutas.
- [x] Implementação da interface web local.
- [x] Modularização da interface web.
- [ ] Avaliação integrada da versão atual.
- [ ] Consolidação dos experimentos computacionais.
- [ ] Análise dos resultados e das limitações.

Até o momento, foram realizadas 12 sessões exploratórias, distribuídas em quatro rodadas de testes, envolvendo diferentes configurações de modelos, quantizações, prompts e parâmetros de geração dos casos.

Essas sessões contribuíram para a identificação de problemas relacionados à fidelidade da persona, à interpretação temporal dos fatos clínicos, à fundamentação das observações do tutor e às limitações da janela de contexto.

Os próximos experimentos contemplam a avaliação integrada das alterações recentes, incluindo:

- Fidelidade das respostas do paciente ao prontuário sintético.
- Ocorrência de informações inventadas ou contraditórias.
- Manutenção do personagem durante a entrevista.
- Qualidade e coerência da devolutiva do tutor.
- Correspondência textual das evidências apresentadas.
- Comportamento do sistema na ausência de uma hipótese diagnóstica.
- Funcionamento da interface web.
- Desempenho computacional dos modelos.
- Utilização dos recursos de hardware.
- Comportamento em entrevistas mais extensas.

As sessões exploratórias são preservadas separadamente na análise experimental, considerando as diferentes configurações utilizadas em cada etapa do desenvolvimento.

A alteração simultânea de diferentes componentes limita a atribuição individual de eventuais melhorias observadas entre as rodadas.

## Limitações e escopo

O sistema foi desenvolvido como uma prova de conceito de uma arquitetura educacional baseada em modelos de linguagem executados localmente.

Os prontuários utilizados são sintéticos e não correspondem a pacientes reais.

A coerência clínica dos casos, a fidelidade das respostas geradas e a qualidade pedagógica das devolutivas ainda estão sujeitas à avaliação.

A validação estrutural do feedback e a verificação textual das evidências não garantem a correção clínica ou a pertinência pedagógica das conclusões produzidas.

O desempenho computacional depende do modelo selecionado, da quantização, do tamanho do contexto, da extensão da entrevista e dos recursos disponíveis no equipamento.

A versão atual não constitui um sistema de diagnóstico clínico, não substitui profissionais de saúde e não deve ser utilizada para orientar decisões assistenciais reais.

A validação clínica formal e a avaliação da eficácia educacional permanecem como possibilidades de continuidade do trabalho.

## Contexto acadêmico

Projeto desenvolvido no âmbito do Trabalho de Conclusão de Curso II (TCC II) do curso de Informática Biomédica da Universidade Federal de Ciências da Saúde de Porto Alegre (UFCSPA).

O trabalho investiga a viabilidade técnica de uma arquitetura de simulação de anamneses clínicas e geração de devolutivas educacionais fundamentadas no método socrático, utilizando modelos de linguagem executados localmente.