# FinControl — Controle de Gastos e Orçamento Pessoal (PostgreSQL + Streamlit)

Aplicação web de controle de gastos e orçamento pessoal construída com **PostgreSQL**, **Python** e **Streamlit**, utilizando **SQL puro com `psycopg` 3** (sem ORM).

O objetivo do projeto é entregar uma base **simples, normalizada e consistente** com foco em:

- **Modelagem relacional na 3FN** com integridade aplicada direto no SGBD
- **Saldo calculado em tempo real** via view (`vw_saldo_conta`), sem dado derivado armazenado
- **Integridade referencial e regras no banco** (`CHECK`, `UNIQUE`, `FK RESTRICT/CASCADE` e `TRIGGER`)
- **SQL puro e visível** (`psycopg` 3 parametrizado) com 17 consultas analíticas documentadas

**Repositório:** https://github.com/MatheusO-Machado/controle-financeiro

---

## Demonstração (telas)

> As imagens ficam em `docs/images/`.

### Dashboard (métricas, gráficos e orçamento × realizado)

![Dashboard](docs/images/dashboard.png)

### Transações (extrato mensal e novos lançamentos)

![Transações](docs/images/transacoes.png)

### Contas (saldos e ativar/inativar)

![Contas](docs/images/contas.png)

### Orçamento (limites mensais por categoria)

![Orçamento](docs/images/orcamento.png)

### Cadastros (usuários e categorias)

![Cadastros](docs/images/cadastros.png)

---

## Modelo lógico

O banco foi normalizado até a **3ª Forma Normal (3FN)** com 6 tabelas (`usuario`, `conta`, `categoria`, `transacao`, `orcamento` e `item_orcamento`), além da view `vw_saldo_conta`, da trigger `trg_item_orcamento_despesa` e dos índices `idx_transacao_data` e `idx_transacao_conta`.

![Modelo Lógico](docs/images/modelo_logico.png)

---

## Funcionalidades

### Dashboard (RF06, RF07, RF08)
- Seletor de mês e ano sincronizado entre as telas.
- Cards com **Receitas do mês**, **Despesas do mês** e **Saldo do mês**.
- **Despesas por categoria** em gráfico de barras horizontais e gráfico de rosca (participação percentual).
- **Saldo por conta ativa** calculado dinamicamente via `vw_saldo_conta`, com destaque visual para saldos negativos.
- Comparativo **Orçamento × Realizado** (gráfico agrupado + tabela) indicando automaticamente status **`OK`** ou **`ESTOUROU`**.

### Transações (RF04)
- Registro de receitas e despesas escolhendo conta ativa, categoria, valor (`> 0`), data e descrição opcional.
- O tipo (`RECEITA` ou `DESPESA`) é definido automaticamente pela categoria escolhida.
- Listagem filtrada por mês com resumo de lançamentos e exclusão segura por ID.

### Contas (RF02, RF06)
- Cadastro de contas do usuário nos tipos **`CARTEIRA`**, **`CORRENTE`** e **`POUPANCA`** com saldo inicial.
- Consulta de saldo atual em tempo real.
- **Inativar / Reativar** conta sem perder o histórico de transações.

### Orçamento (RF05, RF08)
- Criação de um orçamento mensal por usuário (`mes_referencia` sempre no dia 1).
- Definição e atualização de limites mensais por categoria de **`DESPESA`**.
- Exclusão de item individual ou do orçamento completo (com remoção automática dos itens via `ON DELETE CASCADE`).

### Cadastros (RF01, RF03)
- Cadastro de usuários com validação de e-mail único.
- Manutenção do catálogo compartilhado de categorias (`RECEITA` e `DESPESA`).
- Tratamento de erros do PostgreSQL exibidos na interface sem quebrar a aplicação.

---

## Regras de negócio (importantes)

### 1) Saldo não é "digitado": é calculado por transações (RN03)

Para evitar redundância e inconsistência, o saldo atual da conta **não é armazenado em coluna**. Ele é calculado dinamicamente pela view `vw_saldo_conta`:

- `saldo_atual = saldo_inicial + receitas - despesas`

**Benefícios:**
- Elimina risco de saldo desatualizado
- Garante auditoria total a partir do histórico de transações
- Mantém o esquema estritamente na 3FN

### 2) Tipo vem da categoria e valor é sempre positivo (RN02)

- Toda transação exige `valor > 0` (`CHECK` no PostgreSQL).
- A transação não guarda se é receita ou despesa: o tipo vem da `categoria` associada, impedindo divergências.

### 3) Integridade referencial e conta inativa (RN09, RN10)

O PostgreSQL bloqueia exclusões que quebrariam o histórico financeiro:

- Conta com transações → **não pode excluir** (`ON DELETE RESTRICT`)
- Categoria com transações ou itens de orçamento → **não pode excluir** (`ON DELETE RESTRICT`)
- Orçamento excluído → **remove automaticamente seus itens** (`ON DELETE CASCADE`)

Quando uma conta deixa de ser usada, ela deve ser **inativada** (`ativa = FALSE`): o histórico continua preservado e a conta deixa de aparecer para novas transações.

### 4) Orçamento protegido por PK composta e trigger (RN07, RN08, RN11)

- Cada usuário possui no máximo um orçamento por mês (`UNIQUE (id_usuario, mes_referencia)` e `CHECK` exigindo dia 1).
- Em `item_orcamento`, a chave primária composta `(id_orcamento, id_categoria)` garante uma única linha por categoria no mês, com `valor_limite > 0`.
- A trigger `trg_item_orcamento_despesa` impede no banco a inclusão de categorias de `RECEITA` no orçamento.
- Uma categoria estoura o orçamento quando o gasto realizado no mês ultrapassa o limite definido.

---

## Arquitetura (visão geral)

Organização simples em 3 camadas, sem ORM e com SQL explícito:

1. **Interface Web (`app/app.py`)**
   - Telas em Streamlit (`Dashboard`, `Transações`, `Contas`, `Orçamento`, `Cadastros`), gráficos em Altair e tratamento centralizado de `psycopg.Error`.
2. **Acesso a Dados (`app/db.py`)**
   - Leitura de credenciais via `.env` (`python-dotenv`).
   - Conexão com PostgreSQL via `psycopg` 3.
   - Funções `query()` (retorna `DataFrame`) e `execute()` (com commit automático) usando parâmetros `%s`.
3. **Banco de Dados (`sql/`)**
   - Scripts executáveis em ordem em banco vazio:
     - `01_ddl.sql`: tabelas, chaves, restrições, índices, função/trigger e view.
     - `02_dml.sql`: seed fictício, bloco de demonstração (`INSERT`/`UPDATE`/`DELETE`) e testes de violação comentados.
     - `03_consultas.sql`: 17 consultas (`Q01` a `Q17`) cobrindo filtros, `JOIN`, `GROUP BY`, agregações, subconsultas e `HAVING`.

---

## Diagramas (fluxo e arquitetura)

### Fluxo de transação, saldo e orçamento

```mermaid
flowchart LR
  A["Usuário registra Transação"] --> B["Seleciona Conta Ativa e Categoria"]
  B --> C{"Validação PostgreSQL"}
  C -->|"valor <= 0 ou erro FK"| D["Erro exibido na interface"]
  C -->|"Válido"| E["Persiste em transacao"]
  E --> F["vw_saldo_conta recalcula saldo"]
  E --> G["Dashboard atualiza Orçamento × Realizado"]
  G --> H["Status: OK ou ESTOUROU"]
```

### Camadas do projeto (Streamlit → psycopg 3 → PostgreSQL)

```mermaid
flowchart TB
  UI["Interface Web — Streamlit + Altair (app/app.py)"] --> DBPY["Acesso a Dados — psycopg 3 + SQL Puro (app/db.py)"]
  DBPY --> PG["PostgreSQL 14+ (Tabelas, View, Trigger e Índices)"]
  PG --> DBPY
  DBPY --> UI
```

---

## Tecnologias

- **PostgreSQL 14+** (SQL, PL/pgSQL, Views, Triggers e Índices)
- **Python 3.10+**
- **Streamlit** (interface web)
- **psycopg 3** (`psycopg[binary]`) com SQL puro parametrizado
- **Pandas** e **Altair** (manipulação e visualização de dados)
- **python-dotenv** (variáveis de ambiente)

---

## Como baixar e executar

### Requisitos

- PostgreSQL 14+ rodando localmente
- Python 3.10+ (`python --version`)

### Opção 1 — Baixar pelo GitHub (ZIP)

1. Acesse: https://github.com/MatheusO-Machado/controle-financeiro
2. Clique em **Code → Download ZIP**
3. Extraia a pasta e abra um terminal dentro de `controle-financeiro/`

### Opção 2 — Clonar com Git

```bash
git clone [https://github.com/MatheusO-Machado/controle-financeiro.git](https://github.com/MatheusO-Machado/controle-financeiro.git)
cd controle-financeiro
```

### Passo 1 — Criar o banco e rodar os scripts SQL (em ordem)

```bash
createdb -U postgres controle_financeiro
psql -U postgres -d controle_financeiro -f sql/01_ddl.sql
psql -U postgres -d controle_financeiro -f sql/02_dml.sql
psql -U postgres -d controle_financeiro -f sql/03_consultas.sql
```

> **Alternativa sem terminal:** crie o banco `controle_financeiro` no **pgAdmin** ou **DBeaver** e execute `01_ddl.sql`, `02_dml.sql` e `03_consultas.sql` nessa ordem na Query Tool.

### Passo 2 — Configurar o ambiente Python e iniciar o app

Crie o ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual:

- **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`
- **Linux / macOS:** `source .venv/bin/activate`

Instale as dependências, copie `.env.example` para `.env` (preenchendo `DB_PASSWORD`) e execute:

```bash
pip install -r requirements.txt
streamlit run app/app.py
```

---

## Banco de dados e scripts SQL

Os três scripts rodam sem erro em um banco vazio, na ordem `01 → 02 → 03`:

- `sql/01_ddl.sql` — cria as 6 tabelas, chaves primárias/estrangeiras, `CHECK`, `UNIQUE`, índices, trigger `trg_item_orcamento_despesa` e view `vw_saldo_conta`.
- `sql/02_dml.sql` — insere o conjunto inicial de dados (2 usuários, 5 contas, 10 categorias, 26 transações e 3 orçamentos), demonstra operações de `INSERT`, `UPDATE` e `DELETE` e traz 4 comandos comentados para testar violações de integridade.
- `sql/03_consultas.sql` — reúne as 17 consultas do projeto (`Q01–Q05` simples, `Q06–Q10` com `JOIN`, `Q11–Q12` com `GROUP BY`, `Q13–Q14` com funções de agregação, `Q15–Q16` com subconsultas e `Q17` com `HAVING`).

---

## Estrutura do projeto

```text
controle-financeiro/
├── docs/                  # Documentação Word, slides e diagramas
│   └── images/            # Prints das telas e imagem do modelo lógico
├── sql/
│   ├── 01_ddl.sql         # Estrutura física do banco (DDL)
│   ├── 02_dml.sql         # Dados fictícios, DML e testes de integridade
│   └── 03_consultas.sql   # 17 consultas SQL (Q01 a Q17)
├── app/
│   ├── db.py              # Conexão e execução SQL puro (psycopg 3)
│   └── app.py             # Aplicação Streamlit (5 telas)
├── .env.example           # Modelo de configuração do banco
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Próximos passos (melhorias futuras)

- [ ] Autenticação com login e senha
- [ ] Cartão de crédito e controle de parcelamentos
- [ ] Transferências entre contas
- [ ] Transações recorrentes
- [ ] Importação de extratos (CSV/OFX)