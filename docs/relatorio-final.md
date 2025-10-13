# LAB03 — Sprint 2 (Versão Inicial)
**Caracterizando a atividade de *code review* no GitHub**  

## Objetivo
Construir o **dataset filtrado** e registrar as **hipóteses iniciais** que serão avaliadas na Sprint 3, focando em relações entre

## Escopo do Dataset
- Repositórios populares (amostragem por estrelas) com **≥ 100 PRs** (MERGED+CLOSED).
- Pull Requests com **estado final** em **{MERGED, CLOSED}**, **≥ 1 review** e **Δt ≥ 1 hora** entre `created_at` e (`merged_at` ou `closed_at`).
- Repositórios coletados: **189**
- PRs coletados (após filtros): **2453**

## Metodologia (resumo)
- **Coleta** via GitHub GraphQL com script próprio em Python.
- **Filtros** aplicados ainda na coleta (no código):  
  - `states: [CLOSED, MERGED]` na consulta de PRs;  
  - `reviews ≥ 1`;  
  - `hours_to_last_status ≥ 1.0` (do `created_at` até `merged_at`/`closed_at`).  
- **Métricas** por PR:
  - **Tamanho:** `changed_files`, `additions`, `deletions`
  - **Tempo de análise:** `hours_to_last_status`
  - **Descrição:** `body_chars` (tamanho do texto)
  - **Interações:** `participants`, `comments`, `reviews`


## Hipóteses Iniciais (RQ + hipótese informal)

**RQ01 — Tamanho vs *feedback* final (MERGED/CLOSED).**  
Hipótese H1: PRs **menores** (menos arquivos/linhas) tendem a ter maior probabilidade de **MERGE**.

**RQ02 — Tempo de análise vs *feedback* final.**  
Hipótese H2: PRs com **análise mais rápida** (menor `hours_to_last_status`) tendem a ser **MERGED** com maior frequência.

**RQ03 — Descrição vs *feedback* final.**  
Hipótese H3: PRs com **descrições mais detalhadas** (maior `body_chars`) aumentam a chance de **MERGE**.

**RQ04 — Interações vs *feedback* final.**  
Hipótese H4: PRs com **mais interações** (`participants`, `comments`) estão associados a maior probabilidade de **MERGE**.  
(*Nota alternativa a ser verificada na S03: interações podem aumentar também em PRs problemáticos que acabam CLOSED.*)

**RQ05 — Tamanho vs nº de revisões.**  
Hipótese H5: PRs **maiores** exigem **mais revisões** (`reviews`).

**RQ06 — Tempo de análise vs nº de revisões.**  
Hipótese H6: Quanto **maior** o tempo de análise, **maior** o nº de revisões.

**RQ07 — Descrição vs nº de revisões.**  
Hipótese H7: PRs com **descrições melhores** tendem a exigir **menos revisões** (revisões mais objetivas).

**RQ08 — Interações vs nº de revisões.**  
Hipótese H8: Mais **interações** (participantes/comentários) correlacionam com **mais revisões**.

## Entregáveis desta Sprint
- `lab03_repos.csv` (repositórios elegíveis, ≥100 PRs).  
- `lab03_prs.csv` (**dataset filtrado**) contendo:  
  `repo_full, pr_number, pr_url, state, created_at, closed_at, merged_at, hours_to_last_status, changed_files, additions, deletions, body_chars, participants, comments, reviews`.  
- Este **relatório (S02)** com hipóteses iniciais e metodologia.

