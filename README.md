# TCC2 — Simulador de anamnese com LLM local

Protótipo educacional em Python para simular entrevistas clínicas com pacientes fictícios, utilizando um modelo de linguagem executado localmente pelo Ollama.

A implementação atual utiliza um caso sintético fixo de doença arterial obstrutiva periférica (DAOP). O projeto está em desenvolvimento, com foco na representação do paciente, registro das sessões e coleta de métricas de execução.

## Funcionalidades implementadas

- Chat contínuo pelo terminal.
- Carregamento do modelo antes de liberar a entrevista.
- Histórico da conversa mantido em memória durante a sessão.
- Montagem do system prompt a partir de regras e dados estruturados do caso.
- Remoção do diagnóstico de referência dos dados enviados à persona do paciente.
- Regras de linguagem, revelação de informações e interação definidas no prompt.
- Criação automática de pastas numeradas para as sessões.
- Salvamento do prontuário completo usado em cada sessão.
- Registro das mensagens do usuário e do paciente com data e horário.
- Exportação das métricas de cada chamada em CSV.
- Coleta de utilização de CPU e GPU e de memória RAM e VRAM.
- Logs de inicialização, configuração, falhas e encerramento.
- Encerramento por `/sair`, Ctrl+C ou fim da entrada, com tentativa de descarregar o modelo.

As regras do prompt orientam o comportamento do paciente. A fidelidade das respostas aos dados do caso ainda está em avaliação.

## Ambiente utilizado no desenvolvimento

| Componente | Configuração |
| --- | --- |
| Sistema operacional | Windows 11 Pro |
| Terminal | PowerShell |
| Python | 3.12.10 |
| Ollama | 0.40.14 nos testes iniciais |
| Processador | AMD Ryzen 5 3600, 12 CPUs lógicas |
| Memória RAM | 32 GB DDR4 |
| GPU | NVIDIA GeForce GTX 1660 SUPER, 6 GB de VRAM |

Modelo configurado:

```text
qwen3:4b-instruct-2507-q4_K_M
```

As versões das dependências Python estão em `requirements.txt`.

O pacote Python `ollama` é o cliente da API. O aplicativo e o servidor Ollama precisam ser instalados separadamente.

## Estrutura do projeto

```text
TCC2/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── dados_teste/
│   └── daop_001.json
├── prompts/
│   └── persona_paciente.txt
├── simulador/
│   ├── __init__.py
│   ├── contexto.py
│   ├── chat.py
│   ├── historico.py
│   ├── metricas.py
│   ├── hardware.py
│   └── logs.py
├── registros/
│   └── sessao_001/
│       ├── prontuario_oculto.json
│       ├── conversa.txt
│       ├── metricas.csv
│       └── execucao.log
├── models/
└── .venv/
```

As pastas `.venv/`, `models/` e `registros/` são locais e estão ignoradas pelo Git.

| Arquivo | Responsabilidade |
| --- | --- |
| `main.py` | Configura os caminhos, carrega o caso, prepara os registros e inicia o chat. |
| `contexto.py` | Carrega as regras e o prontuário e monta o system prompt. |
| `chat.py` | Controla a entrevista e as chamadas ao Ollama. |
| `historico.py` | Cria a pasta da sessão, salva o prontuário e registra as mensagens. |
| `metricas.py` | Extrai e grava as métricas no CSV. |
| `hardware.py` | Identifica o hardware e acompanha os recursos durante as chamadas. |
| `logs.py` | Configura e encerra o log da sessão. |

## Preparação do ambiente

As instruções abaixo utilizam PowerShell e pressupõem que o repositório já foi clonado.

Na raiz do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

O comando `ollama` deve estar disponível no PATH.

## Servidor Ollama e download do modelo

### Terminal 1: iniciar o servidor

Na raiz do projeto:

```powershell
$env:OLLAMA_MODELS = Join-Path -Path (Get-Location).Path -ChildPath "models"
ollama serve
```

A variável define a pasta de modelos para o servidor iniciado nesse terminal. Deve ser definida novamente ao iniciar o servidor em um novo terminal.

Se o aplicativo Ollama estiver rodando na bandeja do Windows, encerre essa instância antes de iniciar o servidor manualmente.

Mantenha esse terminal aberto durante o uso do simulador. O fluxo atual utiliza o servidor local na porta `11434`.

### Terminal 2: baixar o modelo

Com o servidor ativo, execute na primeira configuração:

```powershell
ollama pull qwen3:4b-instruct-2507-q4_K_M
```

O download usa o servidor configurado no terminal 1 e será armazenado em `models/`.

## Executar o simulador

No terminal 2, na raiz do projeto:

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

O programa prepara a pasta da sessão, salva o prontuário e solicita o carregamento do modelo. Quando aparecer a mensagem de chat pronto, digite as perguntas.

Linhas vazias são ignoradas. Cada resposta aparece completa após a chamada terminar; a aplicação utiliza `stream=False`.

Para encerrar a entrevista:

```text
/sair
```

O programa tenta descarregar o modelo e fecha os registros. O servidor Ollama permanece aberto. Para encerrá-lo, pressione Ctrl+C no terminal 1.

O carregamento inicial do modelo não processa o system prompt. Por isso, a primeira pergunta ainda pode levar mais tempo para responder.

## Caso e contexto do paciente

O caso atual está em:

```text
dados_teste/daop_001.json
```

O prontuário contém identidade, diagnóstico de referência, sintomas, antecedentes, medicamentos, hábitos, características psicossociais e parâmetros iniciais de interação.

O processamento segue esta lógica:

1. Carregar o prontuário completo.
2. Criar uma cópia e remover `diagnostico_referencia`.
3. Combinar essa cópia com as regras de `persona_paciente.txt`.
4. Enviar o resultado como mensagem de sistema.
5. Salvar o prontuário completo na pasta da sessão.

O prontuário original permanece disponível para análise e para o futuro tutor. A persona do paciente recebe a versão filtrada.

Atualmente, novas sessões utilizam o mesmo caso fixo. A geração combinatória ainda será implementada.

## Registros das sessões

As pastas seguem o padrão:

```text
sessao_001
sessao_002
sessao_003
```

O próximo número é calculado a partir das pastas existentes em `registros/`.

Cada sessão possui:

| Arquivo | Conteúdo |
| --- | --- |
| `prontuario_oculto.json` | Cópia completa do caso, incluindo o diagnóstico de referência, salva antes de iniciar o chat. |
| `conversa.txt` | Identificação da sessão e mensagens do usuário e do paciente com data e horário. |
| `metricas.csv` | Uma linha por chamada ao Ollama. |
| `execucao.log` | Eventos da sessão, informações do hardware, configuração da coleta e falhas. |

Os registros permanecem no armazenamento local e não são enviados ao GitHub.

## Métricas de execução

O CSV utiliza:

- Separador `;`.
- Vírgula como separador decimal.
- Codificação UTF-8 com BOM.
- Células vazias para valores indisponíveis.

São registradas as chamadas de carregamento, respostas da entrevista e descarregamento.

| Campo | Significado |
| --- | --- |
| `sessao` | Nome da pasta da sessão. |
| `horario` | Data e horário de gravação das métricas. |
| `modelo` | Modelo informado na resposta ou solicitado pela aplicação. |
| `etapa` | Carregamento, resposta ou descarregamento. |
| `turno` | Número da pergunta; vazio fora dos turnos da entrevista. |
| `status` | Resultado da chamada: sucesso, erro ou interrompido. |
| `duracao_cliente_s` | Tempo da chamada à API medido pelo cliente Python. |
| `tokens_entrada` | Quantidade de tokens de entrada informada pelo Ollama. |
| `tokens_saida` | Quantidade de tokens gerados informada pelo Ollama. |
| `duracao_processamento_entrada_s` | Tempo de processamento da entrada, convertido para segundos. |
| `duracao_geracao_s` | Tempo de geração, convertido para segundos. |
| `tokens_gerados_por_segundo` | Tokens de saída divididos pelo tempo de geração. |
| `motivo_encerramento` | Motivo de conclusão informado pelo Ollama. |
| `gpu_uso_medio_pct` | Média das leituras de utilização da GPU. |
| `vram_max_mib` | Maior ocupação de VRAM observada durante a coleta. |
| `cpu_ollama_medio_pct` | Utilização média estimada de CPU dos processos do Ollama. |
| `ram_ollama_max_mib` | Maior soma de RAM residente observada nesses processos. |

`duracao_cliente_s` exclui a preparação e o encerramento do coletor e a gravação dos arquivos. A janela de coleta de hardware é ligeiramente diferente e sua duração aparece no log.

A duração total da sessão inclui o tempo gasto pelo usuário para ler e digitar.

O status `sucesso` representa o resultado da chamada à API; não avalia a correção da resposta nem garante que todas as métricas de hardware estejam disponíveis.

## Coleta de hardware

O intervalo configurado entre leituras é de `0.2` segundo, definido por `INTERVALO_COLETA_S` em `chat.py`.

### CPU e RAM

São acompanhados o processo servidor Ollama e seus descendentes.

- A utilização de CPU é normalizada pela capacidade total das CPUs lógicas.
- No ambiente com 12 CPUs lógicas, um núcleo lógico totalmente ocupado corresponde a aproximadamente 8,33%.
- A RAM representa a soma de RSS dos processos, em MiB.
- A soma de RSS pode contar páginas compartilhadas mais de uma vez.

### GPU e VRAM

A coleta utiliza NVML e acompanha a GPU de índice `0`.

- Os valores representam a placa inteira, incluindo outras aplicações.
- A média de GPU é registrada somente com pelo menos um segundo de coleta e duas amostras periódicas.
- A VRAM representa o maior valor observado durante a janela.
- O pico de VRAM no descarregamento não representa a memória restante depois que o modelo foi descarregado.

Os máximos são valores observados por amostragem. Janelas muito curtas exigem cuidado na interpretação dos percentuais.

Falhas de coleta ficam no log e podem deixar os quatro campos de hardware vazios, permitindo que a entrevista continue.

## Configuração

Os principais pontos de configuração são:

- `main.py`: modelo, pasta de registros, caminho do caso e caminho do prompt.
- `prompts/persona_paciente.txt`: regras de representação e interação.
- `dados_teste/daop_001.json`: fatos do caso utilizado nos testes.
- `simulador/chat.py`: intervalo da coleta de hardware.

Temperatura, semente de geração e tamanho da janela de contexto não são fixados pelo código atual; são utilizados os valores definidos pelo modelo ou servidor.

## Limitações e próximas etapas

O estado atual corresponde a um protótipo com testes manuais.

- A fidelidade ao prontuário ainda precisa ser avaliada sistematicamente.
- O histórico é mantido durante a execução; não há retomada automática de sessões.
- O histórico enviado está sujeito à janela de contexto do servidor.
- A coleta atual não constitui um benchmark controlado nem isola outras cargas da máquina.
- O monitoramento de GPU utiliza NVML da NVIDIA.
- A numeração das sessões é local à pasta de registros.
- A aplicação ainda não possui interface web.
- O gerador combinatório, o tutor socrático e a integração com diretrizes clínicas, RAG ou banco de dados ainda não foram implementados.
- Não há validação clínica ou de eficácia educacional.