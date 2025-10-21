LAB03 — Relatório Final

Caracterizando a atividade de code review no GitHub
Autor: Bernardo Oliveira Pires · Disciplina: Laboratório de Experimentação de Software
Data: 18/10/2025

1. Introdução

Este trabalho caracteriza empiricamente a atividade de code review no GitHub e investiga como tamanho do PR, tempo de análise, volume da descrição e nível de interação se relacionam com: (i) o feedback final do PR (MERGED ou CLOSED), e (ii) o número de revisões.

1.1 Objetivos

Responder às RQs RQ01–RQ08 com análises estatísticas reprodutíveis.

Estimar tamanhos de efeito (rank-biserial) e correlações (Spearman).

Derivar recomendações práticas para condução de PRs.

1.2 Questões de pesquisa (RQs) e Hipóteses

RQ01 — Tamanho × feedback. H1: PRs menores têm mais chance de MERGE.

RQ02 — Tempo × feedback. H2: PRs analisados mais rápido tendem a MERGE.

RQ03 — Descrição × feedback. H3: descrições maiores aumentam chance de MERGE.

RQ04 — Interações × feedback. H4: mais interações aumentam chance de MERGE.

RQ05 — Tamanho × nº de revisões. H5: PRs maiores exigem mais revisões.

RQ06 — Tempo × nº de revisões. H6: mais tempo ⇒ mais revisões.

RQ07 — Descrição × nº de revisões. H7: descrições maiores/melhores ⇒ menos revisões.

RQ08 — Interações × nº de revisões. H8: mais interações ⇒ mais revisões.

2. Tecnologias e Ferramentas

Plataforma: GitHub GraphQL API.

Linguagem: Python (>=3.10).

Bibliotecas: requests, pandas, numpy, matplotlib, scipy (estatística), python-dateutil.

Reprodutibilidade: scripts versionados; geração automática de CSVs e figuras.

3. Metodologia
3.1 Escopo e Amostragem

População-alvo: PRs públicos de repositórios populares.

Unidade de análise: Pull Request.

Amostragem de repositórios: populares por estrelas, com ≥ 100 PRs encerrados (MERGED + CLOSED).

3.2 Critérios de Inclusão de PRs

Estado final: {MERGED, CLOSED}.

Revisões: reviews ≥ 1.

Tempo mínimo: Δt ≥ 1h entre created_at e (merged_at ou closed_at).

Dataset resultante (pós-filtros): 189 repositórios, 2.453 PRs (≈ 13 PRs/repo em média).

3.3 Métricas Observadas (por PR)

Tamanho: changed_files, additions (linhas adicionadas), deletions (linhas removidas).

Tempo de análise: hours_to_last_status (criação → merge/close).

Descrição: body_chars (nº de caracteres no corpo do PR).

Interações: participants (únicos), comments, reviews.

Desfecho binário: merged_flag (1=MERGED; 0=CLOSED).

3.4 Coleta e Pré-processamento

Coleta: consulta GraphQL com filtros de estado; paginação e retry com backoff.

Pré-processamento: conversão de datas, cálculo de hours_to_last_status, criação de merged_flag.

3.5 Testes Estatísticos e Visualizações

Mann–Whitney U (MERGED vs CLOSED) por métrica + rank-biserial (r_rb).

Convenção: r_rb > 0 indica valores menores no grupo MERGED.

Spearman (ρ): (tamanho/tempo/descrição/interações) × reviews e × merged_flag.

Gráficos:

Boxplots por estado (RQ01–RQ04).

Scatters com linha de tendência (RQ05–RQ08).

Simples, sem estilos/cores personalizados.

3.6 Roteiro de Análises (Scripts)

Coleta: script Python (GraphQL).

S03 análises e gráficos (1 gráfico por RQ): scripts/sprint3_rqs_plots.py

Gera: out/lab03_s03_mannwhitney.csv, out/lab03_s03_spearman.csv, out/lab03_s03_plots/*.png.

4. Resultados
4.1 RQ01 — Tamanho × feedback (MERGED/CLOSED)

Mann–Whitney

changed_files: med(M)=1, med(C)=1, p=1.61e-21, r_rb=−0.187

additions: med(M)=4, med(C)=2, p=5.90e-11, r_rb=−0.153

deletions: med(M)=1, med(C)=1, p=2.03e-18, r_rb=−0.204

Spearman (× merged_flag)

ρ(changed_files, merged_flag)=+0.192 (p≈6.92e-22)

ρ(additions, merged_flag)=+0.132 (p≈4.93e-11)

ρ(deletions, merged_flag)=+0.177 (p≈1.12e-18)

Leitura: PRs ligeiramente maiores tenderam a MERGE (efeitos pequenos).
Hipótese: H1 não suportada.
Figura: out/lab03_s03_plots/rq01_box_additions.png.

4.2 RQ02 — Tempo × feedback

hours_to_last_status: med(M)=92.33h, med(C)=2458.22h, p=2.50e-69, r_rb=+0.423 (moderado).

ρ(hours_to_last_status, merged_flag)=−0.355 (p≈6.09e-74).

Conclusão: MERGED é muito mais rápido.
Hipótese: H2 suportada.
Figura: out/lab03_s03_plots/rq02_box_hours_to_last_status.png.

4.3 RQ03 — Descrição × feedback

body_chars: med(M)=353, med(C)=458, p=0.619, r_rb=+0.012;

ρ(body_chars, merged_flag)=−0.010 (ns).

Conclusão: sem evidência de ganho com descrições maiores.
Hipótese: H3 não suportada.
Figura: out/lab03_s03_plots/rq03_box_body_chars.png.

4.4 RQ04 — Interações × feedback

comments: med(M)=1, med(C)=2, p=9.07e-25, r_rb=+0.240;

participants: med=3 vs 3, p=2.95e-17, r_rb=+0.195;

ρ(comments, merged_flag)=−0.208; ρ(participants, merged_flag)=−0.171.

Conclusão: mais discussão/participantes ⇒ menor chance de MERGE (efeitos pequenos).
Hipótese: H4 não suportada (ocorreu o oposto).
Figura: out/lab03_s03_plots/rq04_box_comments.png.

4.5 RQ05 — Tamanho × nº de revisões

ρ(changed_files, reviews)=0.201; ρ(additions, reviews)=0.207; ρ(deletions, reviews)=0.051.

Conclusão: PRs maiores ⇒ mais revisões (efeito fraco).
Hipótese: H5 suportada.
Figura: out/lab03_s03_plots/rq05_scatter_additions_reviews.png.

4.6 RQ06 — Tempo × nº de revisões

ρ(hours_to_last_status, reviews)=0.143 (p≈1.27e-12).

Conclusão: mais tempo ⇒ mais revisões (efeito fraco).
Hipótese: H6 suportada.
Figura: out/lab03_s03_plots/rq06_scatter_hours_reviews.png.

4.7 RQ07 — Descrição × nº de revisões

ρ(body_chars, reviews)=0.114 (p≈1.72e-08).

Conclusão: descrições maiores associam-se a ligeiramente mais revisões (não menos).
Hipótese: H7 não suportada.
Figura: out/lab03_s03_plots/rq07_scatter_bodychars_reviews.png.

4.8 RQ08 — Interações × nº de revisões

ρ(participants, reviews)=0.436 (p≈1.31e-114); ρ(comments, reviews)=0.256 (p≈5.00e-38).

Conclusão: mais interações ⇒ mais revisões (efeito moderado em participants).
Hipótese: H8 suportada.
Figura: out/lab03_s03_plots/rq08_scatter_participants_reviews.png.

5. Discussão

Tempo é decisivo para MERGE (H2): PRs resolvidos rapidamente têm muito mais chance de integração.

Tamanho não “matou” o merge (H1 não suportada): neste dataset, PRs um pouco maiores foram até mais integrados.

Interações sinalizam risco para merge (H4 não suportada): mais comentários/participantes apareceram com menos MERGE.

Revisões crescem com tamanho, tempo e interação (H5, H6, H8): efeitos fracos a moderados; destacar coordenação e fatiamento de PRs.

Descrição (volume) não elevou merges (H3) e teve pouco efeito em revisões (H7): indica que qualidade > quantidade do texto.

6. Ameaças à Validade

Amostragem por popularidade: projetos grandes podem não refletir a média do GitHub.

Proxy de descrição: body_chars mede volume, não qualidade semântica.

Heterogeneidade: linguagens/períodos/políticas de review variam entre projetos.

Outliers: não removidos; usamos medianas e testes não-paramétricos.

Efeitos pequenos: várias relações têm baixa magnitude; considerar impacto prático.

7. Conclusões

Suportadas: H2, H5, H6, H8.

Não suportadas: H1, H3, H4, H7.

Implicações práticas:

Acelerar a análise (reduzir filas/esperas) está associado a mais MERGE.

Fatiar PRs grandes e controlar a discussão reduzem revisões e risco de não integração.

Descrever melhor (qualidade, não volume) é mais promissor que apenas escrever mais.

8. Artefatos e Reprodutibilidade

Dados (pós-filtros):

out/lab03_repos.csv (repositórios elegíveis, ≥100 PRs encerrados)

out/lab03_prs.csv (PRs filtrados: 189 repositórios; 2.453 PRs)

Resultados (S03):

out/lab03_s03_mannwhitney.csv

out/lab03_s03_spearman.csv

out/lab03_s03_plots/

rq01_box_additions.png

rq02_box_hours_to_last_status.png

rq03_box_body_chars.png

rq04_box_comments.png

rq05_scatter_additions_reviews.png

rq06_scatter_hours_reviews.png

rq07_scatter_bodychars_reviews.png

rq08_scatter_participants_reviews.png

Script principal (S03): scripts/sprint3_rqs_plots.py

Executa testes e gera um gráfico por RQ a partir do out/lab03_prs.csv.

9. Referências (essenciais)

GitHub GraphQL API — Docs oficiais

Bibliotecas Python: pandas, numpy, matplotlib, scipy

10. Apêndices

A. Query GraphQL usada na coleta de PRs (CLOSED/MERGED + paginação).

B. Código: coleta, pré-processamento e geração de gráficos.

C. Tabelas completas de testes (CSV) e amostras visuais dos plots.