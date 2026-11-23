# TCC2 — Simulador de anamnese com paciente e tutor locais

Protótipo educacional em Python para praticar anamnese com um paciente fictício e receber uma avaliação da entrevista. O entrevistador conversa pelo terminal, registra sua hipótese diagnóstica e recebe um relatório em PDF.

A versão atual utiliza um caso sintético fixo de doença arterial obstrutiva periférica (DAOP). O paciente e o tutor usam o mesmo modelo local pelo Ollama, com instruções e contextos próprios. O projeto registra as conversas e mede o desempenho das duas etapas.

## Como funciona uma sessão

1. **Preparação do caso.** A aplicação lê o prontuário sintético, cria uma pasta numerada em `registros/` e salva nela o caso completo. O paciente recebe uma cópia dos dados com o campo `diagnostico_referencia` removido.
2. **Anamnese.** O modelo é carregado antes da primeira pergunta. A cada turno, recebe as regras do paciente e o histórico da entrevista. Perguntas e respostas são gravadas em `conversa.txt`.
3. **Diagnóstico final.** Ao digitar `/sair`, o entrevistador encerra a conversa e informa sua hipótese. Uma resposta como “não sei” também é aceita. A conclusão fica registrada separadamente das falas com o paciente.
4. **Avaliação.** O tutor recebe o prontuário completo, a transcrição com os participantes identificados e o diagnóstico informado pelo entrevistador. Ele produz uma devolutiva estruturada em uma única chamada ao modelo.
5. **Relatório.** A aplicação valida a estrutura da resposta com Pydantic e passa a avaliação em memória para o ReportLab. O terminal informa o caminho do `relatorio.pdf` salvo na pasta da sessão.

O relatório apresenta até dois pontos fortes, cada um acompanhado de uma evidência da entrevista, e até duas oportunidades de melhoria, cada uma com uma pergunta sugerida. A última seção avalia o diagnóstico final à luz do caso e da conversa.

## Ambiente utilizado no desenvolvimento

| Componente | Configuração |
| --- | --- |
| Sistema operacional | Windows 11 Pro |
| Terminal | PowerShell |
| Python | 3.12.10 |
| Ollama | 0.40.14 nos testes iniciais |
| Modelo do paciente e do tutor | `qwen3:4b-instruct-2507-q4_K_M` |
| Processador | AMD Ryzen 5 3600, 12 CPUs lógicas |
| Memória RAM | 32 GB DDR4 |
| GPU | NVIDIA GeForce GTX 1660 SUPER, 6 GB de VRAM |

## Instalação e execução

Os comandos abaixo partem da raiz do repositório. O aplicativo Ollama deve estar instalado no Windows, com o comando `ollama` disponível no `PATH`.

### 1. Preparar o ambiente Python

Na primeira configuração, crie o ambiente virtual e instale as dependências:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Iniciar o servidor Ollama

No **primeiro terminal**, configure a pasta de modelos e inicie o servidor:

```powershell
$env:OLLAMA_MODELS = Join-Path -Path (Get-Location).Path -ChildPath "models"
ollama serve
```

Mantenha esse terminal aberto durante a sessão. A variável vale para o servidor iniciado nele. Repita a configuração ao iniciar o servidor em outro terminal. Se o aplicativo da bandeja do Windows já estiver ocupando a porta `11434`, encerre essa instância antes de iniciar o servidor manualmente.

### 3. Baixar o modelo e iniciar a entrevista

No **segundo terminal**, baixe o modelo na primeira configuração:

```powershell
ollama pull qwen3:4b-instruct-2507-q4_K_M
```

Para iniciar uma sessão:

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

Quando o chat estiver pronto, digite a primeira pergunta. Cada resposta aparece completa ao fim da chamada. Para passar à hipótese diagnóstica, digite `/sair`. Se a sessão for interrompida antes de registrar o diagnóstico, o feedback fica pendente.

O servidor continua disponível após o fim da aplicação. Para encerrá-lo, pressione `Ctrl+C` no primeiro terminal.

## Organização do projeto

```text
TCC2/
├── main.py
├── scripts/
│   ├── __init__.py
│   ├── pipeline.py
│   ├── inferencia.py
│   ├── simulador/
│   │   ├── __init__.py
│   │   ├── contexto.py
│   │   ├── chat.py
│   │   ├── historico.py
│   │   ├── metricas.py
│   │   ├── hardware.py
│   │   └── logs.py
│   └── feedback/
│       ├── __init__.py
│       ├── avaliacao.py
│       ├── tutor.py
│       └── relatorio.py
├── prompts/
│   ├── persona_paciente.txt
│   └── feedback_tutor.txt
├── dados_teste/
│   └── daop_001.json
├── registros/
├── models/
├── .venv/
├── .gitignore
├── requirements.txt
└── README.md
```

| Arquivo | Responsabilidade |
| --- | --- |
| `main.py` | Ponto de entrada. Chama `executar_sessao()`. |
| `scripts/pipeline.py` | Configura o modelo e os caminhos. Coordena a entrevista, a avaliação e a entrega do PDF. |
| `scripts/inferencia.py` | Executa as chamadas ao Ollama e coordena a medição de tempo e hardware para paciente e tutor. |
| `scripts/simulador/contexto.py` | Carrega o prontuário e os prompts. Prepara os dados que a persona do paciente pode usar. |
| `scripts/simulador/chat.py` | Conduz a entrevista, mantém o histórico em memória e solicita o diagnóstico final. |
| `scripts/simulador/historico.py` | Cria a pasta da sessão, preserva o caso e grava as falas com horário e participante. |
| `scripts/simulador/metricas.py` | Extrai as métricas da resposta do Ollama e escreve o CSV. |
| `scripts/simulador/hardware.py` | Acompanha CPU, RAM, GPU e VRAM durante as chamadas. |
| `scripts/simulador/logs.py` | Configura e fecha o arquivo de log. |
| `scripts/feedback/avaliacao.py` | Lê os registros da sessão e monta as mensagens do tutor. |
| `scripts/feedback/tutor.py` | Define a estrutura do feedback, chama o modelo e valida a resposta. |
| `scripts/feedback/relatorio.py` | Gera o PDF a partir do feedback validado. |

## Registros das sessões

Uma sessão concluída produz cinco arquivos:

```text
registros/sessao_001/
├── prontuario_oculto.json
├── conversa.txt
├── metricas.csv
├── execucao.log
└── relatorio.pdf
```

| Arquivo | Conteúdo |
| --- | --- |
| `prontuario_oculto.json` | Cópia integral do caso utilizado, incluindo o diagnóstico de referência. |
| `conversa.txt` | Identificação da sessão, modelo, caso, falas com data e horário e diagnóstico final do entrevistador. |
| `metricas.csv` | Uma linha por chamada ao Ollama, incluindo a avaliação do tutor. |
| `execucao.log` | Configuração do hardware, eventos da anamnese, coleta por etapa, validação da avaliação e eventuais falhas. |
| `relatorio.pdf` | Devolutiva entregue ao entrevistador. |

A numeração é local e segue as pastas existentes em `registros/`. O Git ignora `registros/`, `models/` e `.venv/`.

## Métricas e interpretação

O paciente e o tutor utilizam a mesma função de inferência. O campo `etapa` identifica o trabalho realizado:

| Etapa | O que foi medido |
| --- | --- |
| `carregamento_modelo` | Solicitação de carregamento antes da entrevista. |
| `resposta_modelo` | Resposta do paciente a uma pergunta, identificada pelo número do turno. |
| `descarregamento_modelo` | Solicitação de liberação do modelo ao encerrar a anamnese. |
| `feedback_tutor` | Chamada única para avaliar a entrevista completa. |

Na configuração atual, o modelo permanece carregado entre os turnos do paciente. Ao encerrar a anamnese, a aplicação solicita seu descarregamento. O tutor faz uma nova chamada com seu próprio contexto e solicita a liberação do modelo ao final. Esse fluxo serve de referência para uma futura comparação com o modelo mantido em memória entre as etapas.

### Campos do CSV

O arquivo utiliza UTF-8 com BOM, ponto e vírgula como delimitador e vírgula decimal. Valores indisponíveis ficam com a célula vazia.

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

`duracao_cliente_s` inclui a espera pela chamada ao Ollama. Somar o tempo de carregamento ou geração a esse valor contaria parte da espera duas vezes. A preparação e o encerramento do coletor ficam fora desse cronômetro. Já `duracao_anamnese_s`, registrado no log, inclui o tempo que o entrevistador passa lendo e digitando.

O carregamento inicial prepara o modelo. O processamento do prompt do paciente ocorre na primeira pergunta, que pode levar mais tempo que os turnos seguintes. O status `sucesso` indica que a chamada à API foi concluída. A validação da estrutura do feedback ocorre em uma etapa posterior e aparece no log.

### Escopo da coleta de hardware

- O intervalo de coleta é de 0,2 segundo, configurado por `INTERVALO_COLETA_S` em `scripts/inferencia.py`.
- CPU e RAM abrangem o servidor Ollama e seus descendentes. Em um processador com 12 CPUs lógicas, um núcleo lógico ocupado durante toda a chamada corresponde a aproximadamente 8,33% da capacidade total. A soma das memórias residentes pode contar páginas compartilhadas mais de uma vez.
- GPU e VRAM são coletadas via NVML para a placa de índice `0`. As leituras incluem o uso da placa por outros programas.
- A média de utilização da GPU exige pelo menos um segundo de coleta e duas amostras periódicas. Uma célula vazia pode indicar que a chamada foi curta demais.
- Os máximos de RAM e VRAM são os maiores valores observados por amostragem. Falhas de coleta são registradas no log.

## Estado de validação e próximos experimentos

A pipeline foi exercitada de ponta a ponta com o caso sintético de DAOP. Em uma sessão manual, o sistema registrou 13 turnos, recebeu o diagnóstico final, mediu a chamada do tutor e gerou o relatório em PDF. Essa execução verifica a integração dos componentes. A qualidade clínica do feedback e a eficácia educacional continuam em avaliação.

Os próximos experimentos incluem:

- **Fidelidade do paciente.** Verificar se preserva a pessoa, a quantidade e o significado temporal dos fatos. Um exemplo observado foi relatar “há 55 anos” quando o caso dizia “aos 55 anos”.
- **Fundamentação do tutor.** Verificar se cada elogio ou crítica pode ser sustentado por uma fala da entrevista. Em teste manual, o tutor atribuiu à conversa uma informação disponível apenas no prontuário oculto.
- **Desempenho.** Repetir a avaliação da mesma transcrição para comparar configurações, incluindo o descarregamento atual e a permanência do modelo em memória entre os dois papéis.
- **Entrevistas longas.** Avaliar a preservação de informações do início e do fim da conversa à medida que a entrada se aproxima da janela de contexto.

O caso de teste e os prompts podem ser alterados em `dados_teste/` e `prompts/`. A seleção do modelo e dos caminhos fica em `scripts/pipeline.py`. Temperatura, semente e tamanho de contexto seguem as configurações do modelo ou do servidor. A geração combinatória de casos e a interface web permanecem como etapas futuras.