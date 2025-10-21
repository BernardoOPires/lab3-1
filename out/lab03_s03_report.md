    # LAB03 — Sprint 3: Análises Estatísticas e Visualizações (versão com 1 gráfico por RQ)
    Gerado em 2025-10-21 12:15.

    ## Testes (Mann–Whitney U; MERGED vs CLOSED)
    - **hours_to_last_status**: med(M)=92.33, med(C)=2458.218, U=408203, p=< 0.001, r_rb=0.423
- **comments**: med(M)=1.0, med(C)=2.0, U=537560, p=< 0.001, r_rb=0.240
- **changed_files**: med(M)=1.0, med(C)=1.0, U=840026, p=< 0.001, r_rb=-0.187
- **deletions**: med(M)=1.0, med(C)=1.0, U=851832, p=< 0.001, r_rb=-0.204
- **participants**: med(M)=3.0, med(C)=3.0, U=569747, p=< 0.001, r_rb=0.195
- **additions**: med(M)=4.0, med(C)=2.0, U=816161, p=< 0.001, r_rb=-0.153

    ## Correlações (Spearman)
    - **participants × reviews**: ρ=0.436, p=< 0.001 (n=2453)
- **hours_to_last_status × merged_flag**: ρ=-0.355, p=< 0.001 (n=2453)
- **comments × reviews**: ρ=0.256, p=< 0.001 (n=2453)
- **comments × merged_flag**: ρ=-0.208, p=< 0.001 (n=2453)
- **additions × reviews**: ρ=0.207, p=< 0.001 (n=2453)
- **changed_files × reviews**: ρ=0.201, p=< 0.001 (n=2453)
- **changed_files × merged_flag**: ρ=0.192, p=< 0.001 (n=2453)
- **deletions × merged_flag**: ρ=0.177, p=< 0.001 (n=2453)

    ## Gráficos por RQ (arquivos gerados)
    - RQ01: rq01_box_additions.png
    - RQ02: rq02_box_hours_to_last_status.png
    - RQ03: rq03_box_body_chars.png
    - RQ04: rq04_box_comments.png
    - RQ05: rq05_scatter_additions_reviews.png
    - RQ06: rq06_scatter_hours_reviews.png
    - RQ07: rq07_scatter_bodychars_reviews.png
    - RQ08: rq08_scatter_participants_reviews.png

    > Pasta de figuras: `lab03_s03_plots/`