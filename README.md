# Automacao Log

Automacao para limpeza de logs no SQL Server usando Python.

O projeto conecta em multiplos bancos, mede o tamanho atual dos arquivos de log, altera temporariamente o recovery model para `SIMPLE`, executa `DBCC SHRINKFILE`, volta o banco para `FULL`, mede o tamanho final e envia um resumo da execucao para o Teams. A execucao tambem gera logs locais para auditoria e troubleshooting.

## Arquitetura do Projeto

```text
AUTOMACAO LOG/
|-- main.py
|-- .env
|-- .env.example
|-- requirements.txt
|-- logs/
`-- app/
    |-- __init__.py
    |-- config.py
    |-- logger.py
    |-- database.py
    |-- log_cleaner.py
    |-- monitoramento_disco.py
    `-- teams_notifier.py
```

### `main.py`

Arquivo principal da aplicacao.

Responsabilidades:

- Inicializar o logger.
- Chamar o processamento dos bancos configurados.
- Montar a mensagem final.
- Enviar o resumo para o Teams.

O `main.py` deve permanecer simples para facilitar manutencao, testes e futuras automatizacoes.

### `app/config.py`

Centraliza as configuracoes do projeto.

Responsabilidades:

- Carregar variaveis do arquivo `.env`.
- Definir os bancos que serao processados.
- Definir dados de conexao com SQL Server.
- Definir configuracoes do Teams.
- Definir caminhos base, como a pasta `logs/`.

### `app/logger.py`

Configura o logging local da aplicacao.

Responsabilidades:

- Criar a pasta `logs/`, se ela ainda nao existir.
- Configurar o arquivo `logs/sql_log_cleaner.log`.
- Definir formato e nivel dos registros.

### `app/database.py`

Centraliza a conexao com SQL Server.

Responsabilidades:

- Montar a connection string ODBC.
- Abrir conexoes com `autocommit=True`.
- Permitir conexao com `master` ou com bancos especificos.

O `autocommit=True` e importante porque comandos como `ALTER DATABASE` e `DBCC SHRINKFILE` precisam ser executados fora de uma transacao explicita.

### `app/log_cleaner.py`

Contem a regra principal de limpeza dos transaction logs.

Responsabilidades:

- Consultar arquivos de transaction log.
- Medir tamanho antes da limpeza.
- Alterar recovery model para `SIMPLE`.
- Executar `DBCC SHRINKFILE`.
- Voltar recovery model para `FULL`.
- Medir tamanho depois da limpeza.
- Calcular quanto foi limpo.
- Tratar falhas por banco individualmente.
- Continuar a execucao mesmo se algum banco falhar.
- Tentar voltar o banco para `FULL` em caso de erro.

### `app/teams_notifier.py`

Centraliza o envio de notificacoes para o Microsoft Teams.

Responsabilidades:

- Validar se a URL do webhook foi configurada.
- Enviar mensagem via webhook do Microsoft Teams.
- Registrar erro local caso a notificacao falhe.

### `logs/`

Pasta onde ficam os logs locais da aplicacao.

Arquivo gerado:

```text
logs/sql_log_cleaner.log
```

## Fluxo de Execucao

Ao executar o projeto, o seguinte fluxo acontece:

1. O `main.py` inicializa o logger.
2. As configuracoes sao carregadas a partir do `.env`.
3. A aplicacao percorre a lista de bancos configurada em `app/config.py`.
4. Para cada banco:
   - Conecta no banco.
   - Mede o tamanho atual do transaction log.
   - Altera o recovery model para `SIMPLE`.
   - Executa `DBCC SHRINKFILE` para cada arquivo de log encontrado.
   - Volta o recovery model para `FULL`.
   - Mede novamente o tamanho do transaction log.
   - Calcula a diferenca em MB.
   - Registra o resultado no log local.
5. Se um banco falhar:
   - O erro e registrado.
   - A aplicacao tenta voltar o banco para `FULL`.
   - A execucao continua nos proximos bancos.
6. Ao final, a aplicacao monta um resumo geral.
7. O resumo e enviado para o Teams.
8. A finalizacao da execucao e registrada no log local.

## Tecnologias Utilizadas

- Python
- SQL Server
- ODBC Driver for SQL Server
- Teams webhook
- Arquivo `.env` para configuracao
- Logging nativo do Python

## Dependencias

As dependencias do projeto estao no arquivo `requirements.txt`:

```text
pyodbc
python-dotenv
requests
```

### Para que serve cada dependencia

| Dependencia | Uso |
| --- | --- |
| `pyodbc` | Conexao com SQL Server via ODBC |
| `python-dotenv` | Leitura das variaveis do arquivo `.env` |
| `requests` | Envio de mensagens para o webhook do Microsoft Teams |

## Como Instalar no Windows

### 1. Instalar Python

Instale uma versao recente do Python 3.

Durante a instalacao, marque a opcao:

```text
Add Python to PATH
```

Depois valide no terminal:

```bash
python --version
```

### 2. Instalar ODBC Driver do SQL Server

Instale o driver ODBC para SQL Server no Windows.

O projeto usa por padrao:

```text
ODBC Driver 17 for SQL Server
```

Se o ambiente usar outro driver, ajuste a variavel `DB_DRIVER` no arquivo `.env`.

### 3. Criar ambiente virtual

No diretorio do projeto:

```bash
python -m venv .venv
```

Ative o ambiente virtual:

```bash
.venv\Scripts\activate
```

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

## Como Configurar

Crie um arquivo `.env` na raiz do projeto com base no `.env.example`.

Exemplo:

```env
DB_SERVER=SERVIDOR_SQL
DB_USER=usuario_sql
DB_PASSWORD=senha_sql
DB_DRIVER=ODBC Driver 17 for SQL Server
TARGET_SIZE_MB=64
TEAMS_WEBHOOK_URL= URL do webhook do Microsoft Teams para notificações
```

### Variaveis do `.env`

| Variavel | Descricao |
| --- | --- |
| `DB_SERVER` | Servidor ou instancia do SQL Server |
| `DB_USER` | Usuario usado na conexao |
| `DB_PASSWORD` | Senha do usuario |
| `DB_DRIVER` | Driver ODBC instalado no Windows |
| `TARGET_SIZE_MB` | Tamanho alvo do arquivo de log apos o shrink |
| `TEAMS_WEBHOOK_URL` | URL do webhook do Microsoft Teams que recebera o resumo |

### Bancos processados

A lista de bancos fica em `app/config.py`:

```python
DATABASES = [
    "CTV****",
    "in****",
    "Inlog****",
]
```

Para adicionar ou remover bancos, altere essa lista.

## Como Executar

Com o ambiente virtual ativado:

```bash
python main.py
```

Se tudo estiver configurado corretamente, a aplicacao ira:

- Processar os bancos configurados.
- Gerar logs em `logs/sql_log_cleaner.log`.
- Enviar o resumo para o Teams.

## Como Automatizar com Agendador de Tarefas

No Windows, e possivel executar o projeto automaticamente usando o Agendador de Tarefas.

### 1. Abrir o Agendador

Abra o menu Iniciar e procure por:

```text
Agendador de Tarefas
```

### 2. Criar uma nova tarefa

Use a opcao:

```text
Criar Tarefa
```

Evite usar a opcao "Criar Tarefa Basica" se precisar configurar usuario, permissoes e diretorio de execucao com mais controle.

### 3. Aba Geral

Configure:

- Nome: `Limpeza Logs SQL Server`
- Marque: `Executar estando o usuario conectado ou nao`
- Marque: `Executar com privilegios mais altos`

### 4. Aba Disparadores

Crie o agendamento desejado.

Exemplos comuns:

- Diario fora do horario comercial.
- Semanalmente aos domingos.
- Mensalmente em janela de manutencao.

### 5. Aba Acoes

Configure a acao como `Iniciar um programa`.

Programa/script:

```text
C:\caminho\do\projeto\.venv\Scripts\python.exe
```

Argumentos:

```text
main.py
```

Iniciar em:

```text
C:\caminho\do\projeto
```

O campo "Iniciar em" e importante porque garante que o Python encontre o `.env`, a pasta `app/` e os arquivos do projeto corretamente.

### 6. Validar execucao

Apos salvar a tarefa:

1. Clique com o botao direito na tarefa.
2. Selecione `Executar`.
3. Verifique o arquivo `logs/sql_log_cleaner.log`.
4. Confirme se a mensagem chegou no Teams.

## Exemplo de Saida

### Teams

```text
Limpeza de logs SQL Server

05/05/2026 11:30:00
Total limpo: 512.00 MB

CTVoicer
Antes: 256.00 MB
Depois: 64.00 MB
Limpo: 192.00 MB

inlog
Antes: 384.00 MB
Depois: 64.00 MB
Limpo: 320.00 MB

Inlog_Teste
Erro: mensagem de erro retornada pelo SQL Server
```

### Log local

```text
2026-05-05 11:30:00,123 - INFO - Iniciando processo
2026-05-05 11:30:05,456 - INFO - CTVoicer OK | Antes: 256.00 MB | Depois: 64.00 MB | Limpo: 192.00 MB
2026-05-05 11:30:10,789 - INFO - inlog OK | Antes: 384.00 MB | Depois: 64.00 MB | Limpo: 320.00 MB
2026-05-05 11:30:12,345 - ERROR - Inlog_Teste ERRO: mensagem de erro retornada pelo SQL Server
2026-05-05 11:30:13,000 - INFO - Processo finalizado
```

## Boas Praticas Adotadas

- Separacao de responsabilidades por modulo.
- Configuracoes fora do codigo-fonte usando `.env`.
- Tratamento de erro individual por banco.
- Continuidade da execucao mesmo quando um banco falha.
- Tentativa de retorno para recovery model `FULL` em caso de erro.
- Registro local da execucao para auditoria.
- Notificacao centralizada via Microsoft Teams.
- Uso de `autocommit=True` para comandos administrativos no SQL Server.
- Uso de `.env.example` para documentar configuracoes sem expor credenciais.

## Observacoes Importantes sobre SQL Server

### `DBCC SHRINKFILE`

O comando `DBCC SHRINKFILE` reduz o tamanho fisico do arquivo de log.

Esse comando deve ser usado com criterio. Shrink frequente pode indicar problemas de configuracao, ausencia de backup de log ou crescimento inadequado dos arquivos.

Boas praticas:

- Execute em janela de manutencao.
- Evite agendamento muito frequente sem necessidade real.
- Monitore crescimento recorrente dos logs.
- Garanta que backups de transaction log existem quando o banco usa recovery model `FULL`.
- Defina um tamanho alvo realista para evitar que o arquivo cresca novamente logo apos a limpeza.

### Permissoes Necessarias

O usuario configurado no `.env` precisa ter permissoes para:

- Conectar nos bancos.
- Consultar `sys.database_files`.
- Executar `ALTER DATABASE`.
- Executar `DBCC SHRINKFILE`.

Em ambientes produtivos, valide essas permissoes com o DBA responsavel antes de automatizar a rotina.
