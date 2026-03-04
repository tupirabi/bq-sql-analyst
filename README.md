# bq-sql-analyst

Spec-aware natural language to BigQuery SQL (with safety checks).

---

## Table of contents

- [Quick start](#quick-start)
- [Project goals](#project-goals)
- [Architecture](#architecture)
- [Usage](#usage)
- [Eval workflow](#eval-workflow)
- [Example configs](#example-configs)
- [Installation](#installation)
- [Development](#development)

---

## Quick start

```bash
poetry install
poetry run bq-analyst ask "Select user_id from analytics.events" --schema examples/schema.yaml
```

---

## Project goals

- **Safe SQL generation** — Only allowed tables/columns from schema; no destructive operations
- **Spec compliance** — Required output columns, date filters, and limits enforced
- **Cost awareness** — Optional BigQuery dry-run to estimate bytes scanned
- **Testable** — Golden eval cases for regression testing

## Architecture

Pipeline flow from question to validated SQL:

```mermaid
flowchart TD
    subgraph Input
        Q["Natural language question"]
        S[(Schema / Spec)]
    end

    subgraph Generation
        P[Build prompt]
        L[LLM / Mock]
        R[Raw SQL]
    end

    subgraph Validation["Validation & repair"]
        V{Valid?}
        RP[Repair loop]
    end

    subgraph Output
        F[Final SQL]
        C["Cost estimate (-e)"]
    end

    Q --> P
    S --> P
    P --> L --> R
    R --> V
    V -->|yes| F
    V -->|no| RP --> R
    F -.->|optional| C
```

## Usage

Invoke via `poetry run bq-analyst` (or `bq-analyst` if installed globally).

| Command           | Description                          |
| ----------------- | ------------------------------------ |
| `ask`             | Generate SQL from a natural language question and schema |
| `ask-spec`        | Generate SQL from a spec (required columns, constraints) |
| `eval`            | Run golden test cases against the pipeline |
| `promote-failures`| Promote captured failures into eval cases |
| `version`         | Print version                        |

---

### `ask`

Generates BigQuery SQL from a natural language question, constrained by the provided schema.

**Arguments**

| Argument   | Required | Description                    |
| ---------- | -------- | ------------------------------ |
| `question` | Yes      | Natural language question      |

**Options**

| Option        | Short | Required | Description                    |
| ------------- | ----- | -------- | ------------------------------ |
| `--schema`    | `-s`  | Yes      | Path to schema YAML file       |
| `--verbose`   | `-v`  | No       | Print prompt, SQL, validation  |
| `--estimate-cost` | `-e` | No   | Run BigQuery dry-run for cost  |

**Example**

```bash
poetry run bq-analyst ask "Select user_id from analytics.events" --schema examples/schema.yaml
```

---

### `ask-spec`

Generates SQL from a spec file that defines the question, required output columns, date filters, and limits.

**Options**

| Option      | Short | Required | Description              |
| ----------- | ----- | -------- | ------------------------ |
| `--spec`    | `-p`  | Yes      | Path to spec YAML file   |
| `--verbose` | `-v`  | No       | Print prompt, SQL, validation |
| `--estimate-cost` | `-e` | No   | Run BigQuery dry-run for cost |

**Example**

```bash
poetry run bq-analyst ask-spec --spec examples/spec.yaml
```

---

### `eval`

Runs golden test cases: generates SQL for each case and checks expected tables, columns, and limit presence.

**Options**

| Option      | Short | Required | Description                |
| ----------- | ----- | -------- | -------------------------- |
| `--schema`  | `-s`  | Yes      | Path to schema YAML file   |
| `--cases`   | `-c`  | Yes      | Path to eval cases YAML    |

**Example**

```bash
poetry run bq-analyst eval \
  --schema examples/schema.yaml \
  --cases examples/eval_cases.yaml
```

---

### `promote-failures`

Promotes captured eval failures from `eval_dataset/failures.yaml` into the target eval cases file. Run after `eval` when failures occur.

**Options**

| Option    | Short | Required | Description              |
| --------- | ----- | -------- | ------------------------ |
| `--cases` | `-c`  | Yes      | Path to eval cases YAML  |

**Example**

```bash
poetry run bq-analyst promote-failures --cases examples/eval_cases.yaml
```

---

## Eval workflow

1. Run `eval` — failures are recorded to `eval_dataset/failures.yaml`
2. Run `promote-failures` — append failures as new cases to your eval file
3. Improve the model or prompts to pass the new cases
4. Repeat

## Example configs

Sample YAML files used by the commands above.

| Path                         | Description                          |
| ---------------------------- | ------------------------------------ |
| `examples/schema.yaml`       | Allowed tables and columns           |
| `examples/spec.yaml`         | Query spec for `ask-spec`            |
| `examples/eval_cases.yaml`   | Golden test cases for `eval`        |
| `eval_dataset/failures.yaml` | Captured failures (auto-populated)  |

### schema.yaml

Defines allowed tables and columns. Used by `ask` and referenced by `spec.yaml`.

```yaml
tables:
  - name: analytics.events
    columns:
      - { name: event_date, type: DATE }
      - { name: user_id, type: STRING }
      - { name: country, type: STRING }
      - { name: event_name, type: STRING }
```

### spec.yaml

Query spec with required output columns, date filters, and limits. Used by `ask-spec`.

```yaml
question: 'DAU by country for last 30 days'
schema_path: 'examples/schema.yaml'

constraints:
  require_limit: true
  default_limit: 200
  date_range_days: 30
  date_column: 'event_date'

required_columns:
  - name: 'country'
  - name: 'dau'
```

### eval_cases.yaml

Golden test cases for the `eval` command. Each case has a question and expected SQL shape.

```yaml
cases:
  - name: simple_select
    question: 'Select user_id from analytics.events'
    expected_tables: [analytics.events]
    expected_columns: [user_id]
    require_limit: true

  - name: count_users
    question: 'Count users'
    expected_columns: [user_count]
    require_limit: true
```

## Installation

**Prerequisites:** Python 3.11, [Poetry](https://python-poetry.org/)

```bash
poetry install
```

## Development

```bash
poetry run pytest
```
