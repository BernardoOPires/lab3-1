#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os, math, argparse
from datetime import datetime
from textwrap import dedent

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # segura para ambientes sem GUI (opcional)
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu, spearmanr

# ---------------------- Helpers base ----------------------

def load_filtered_prs(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    num_cols = ["hours_to_last_status","changed_files","additions","deletions",
                "body_chars","participants","comments","reviews"]
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    valid = (
        df["state"].isin(["MERGED","CLOSED"]) &
        (df["reviews"] >= 1) &
        (df["hours_to_last_status"] >= 1.0)
    )
    df = df[valid].copy()
    df["merged_flag"] = (df["state"] == "MERGED").astype(int)
    return df

def rank_biserial_from_U(U: float, n1: int, n2: int) -> float:
    if n1 <= 0 or n2 <= 0:
        return float("nan")
    return 1.0 - (2.0 * U)/(n1*n2)

def mann_whitney_with_effect(x1: pd.Series, x0: pd.Series):
    a = x1.dropna().values
    b = x0.dropna().values
    if len(a)==0 or len(b)==0:
        return dict(U=np.nan, p=np.nan, r_rb=np.nan, n1=len(a), n0=len(b))
    res = mannwhitneyu(a, b, alternative="two-sided")
    r_rb = rank_biserial_from_U(res.statistic, len(a), len(b))
    return dict(U=float(res.statistic), p=float(res.pvalue), r_rb=float(r_rb), n1=len(a), n0=len(b))

def safe_spearman(a: pd.Series, b: pd.Series):
    a = pd.to_numeric(a, errors="coerce")
    b = pd.to_numeric(b, errors="coerce")
    m = ~(a.isna() | b.isna())
    if m.sum() < 3:
        return (np.nan, np.nan, int(m.sum()))
    rho, p = spearmanr(a[m], b[m])
    return (float(rho), float(p), int(m.sum()))

# ---------------------- Gráficos simples ----------------------

def save_boxplot_two_groups(df: pd.DataFrame, metric: str, outdir: str, fname: str,
                            ylabel: str = None, title: str = None):
    fig = plt.figure()
    data = [
        df.loc[df["state"]=="MERGED", metric].dropna(),
        df.loc[df["state"]=="CLOSED", metric].dropna()
    ]
    plt.boxplot(data, labels=["MERGED","CLOSED"], showfliers=False)
    if title: plt.title(title)
    plt.ylabel(ylabel or metric)
    path = os.path.join(outdir, fname)
    plt.savefig(path, bbox_inches="tight", dpi=130)
    plt.close(fig)
    return path

def save_scatter(df: pd.DataFrame, x_col: str, y_col: str, outdir: str, fname: str,
                 xlabel: str = None, ylabel: str = None, title: str = None,
                 logx: bool = True, trendline: bool = True):
    """Scatter minimalista (eixo X em log1p por padrão para reduzir assimetria)."""
    x = pd.to_numeric(df[x_col], errors="coerce")
    y = pd.to_numeric(df[y_col], errors="coerce")
    m = ~(x.isna() | y.isna())
    x = x[m]; y = y[m]

    # transformação log1p no X (mais legível em métricas de contagem com cauda longa)
    if logx:
        x_plot = np.log1p(x)
        x_label = (xlabel or x_col) + " (log1p)"
    else:
        x_plot = x
        x_label = (xlabel or x_col)

    fig = plt.figure()
    plt.scatter(x_plot, y, s=10)  # sem cor definida
    if trendline and len(x_plot) >= 2:
        try:
            z = np.polyfit(x_plot, y, 1)
            p = np.poly1d(z)
            xs = np.linspace(float(np.min(x_plot)), float(np.max(x_plot)), 100)
            plt.plot(xs, p(xs))  # linha padrão
        except Exception:
            pass
    if title: plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(ylabel or y_col)
    path = os.path.join(outdir, fname)
    plt.savefig(path, bbox_inches="tight", dpi=130)
    plt.close(fig)
    return path

# ---------------------- Main ----------------------

def main():
    ap = argparse.ArgumentParser(description="LAB03 S03 — testes + gráficos (pelo menos 1 por RQ)")
    ap.add_argument("--prs-csv", default="out/lab03_prs.csv", help="CSV filtrado da S02")
    ap.add_argument("--out-prefix", default="out/lab03_s03", help="Prefixo de saída (sem extensão)")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(args.out_prefix), exist_ok=True)
    plots_dir = f"{args.out_prefix}_plots"
    os.makedirs(plots_dir, exist_ok=True)

    df = load_filtered_prs(args.prs_csv)

    # ---------- Testes (mantidos) ----------
    metrics = ["changed_files","additions","deletions",
               "hours_to_last_status","body_chars","participants","comments","reviews"]

    mw_rows = []
    for m in metrics:
        x_m = df.loc[df["state"]=="MERGED", m]
        x_c = df.loc[df["state"]=="CLOSED", m]
        res = mann_whitney_with_effect(x_m, x_c)
        med_m = float(np.nanmedian(x_m)) if len(x_m.dropna()) else np.nan
        med_c = float(np.nanmedian(x_c)) if len(x_c.dropna()) else np.nan
        mw_rows.append({
            "metric": m,
            "median_merged": round(med_m,3) if not math.isnan(med_m) else np.nan,
            "median_closed": round(med_c,3) if not math.isnan(med_c) else np.nan,
            "U": res["U"],
            "p_value": res["p"],
            "rank_biserial_r": res["r_rb"],
            "n_merged": res["n1"],
            "n_closed": res["n0"],
            "significant_0.05": (res["p"] < 0.05) if not math.isnan(res["p"]) else False
        })
    mw_df = pd.DataFrame(mw_rows).sort_values("p_value")
    mw_csv = f"{args.out_prefix}_mannwhitney.csv"
    mw_df.to_csv(mw_csv, index=False)

    corr_pairs = [
        ("changed_files","reviews"), ("additions","reviews"), ("deletions","reviews"),
        ("hours_to_last_status","reviews"), ("body_chars","reviews"),
        ("participants","reviews"), ("comments","reviews"),
        ("changed_files","merged_flag"), ("additions","merged_flag"), ("deletions","merged_flag"),
        ("hours_to_last_status","merged_flag"), ("body_chars","merged_flag"),
        ("participants","merged_flag"), ("comments","merged_flag"), ("reviews","merged_flag"),
    ]
    corr_rows = []
    for a,b in corr_pairs:
        rho,p,n = safe_spearman(df[a], df[b])
        corr_rows.append({
            "var_x": a, "var_y": b,
            "spearman_rho": rho, "p_value": p, "n": n,
            "significant_0.05": (p < 0.05) if not math.isnan(p) else False
        })
    corr_df = pd.DataFrame(corr_rows).sort_values("p_value")
    corr_csv = f"{args.out_prefix}_spearman.csv"
    corr_df.to_csv(corr_csv, index=False)

    # ---------- Gráficos "mínimos" por RQ ----------
    # RQ01 — Tamanho × feedback: boxplot de additions (1 gráfico)
    rq01_box = save_boxplot_two_groups(
        df, "additions", plots_dir,
        fname="rq01_box_additions.png",
        ylabel="Linhas adicionadas",
        title="RQ01 — additions (MERGED vs CLOSED)"
    )

    # RQ02 — Tempo × feedback: boxplot de hours_to_last_status (1 gráfico)
    rq02_box = save_boxplot_two_groups(
        df, "hours_to_last_status", plots_dir,
        fname="rq02_box_hours_to_last_status.png",
        ylabel="Horas até última ação",
        title="RQ02 — tempo de análise (MERGED vs CLOSED)"
    )

    # RQ03 — Descrição × feedback: boxplot de body_chars (1 gráfico, mesmo sem significância)
    rq03_box = save_boxplot_two_groups(
        df, "body_chars", plots_dir,
        fname="rq03_box_body_chars.png",
        ylabel="Body chars (tamanho do texto)",
        title="RQ03 — descrição (MERGED vs CLOSED)"
    )

    # RQ04 — Interações × feedback: boxplot de comments (1 gráfico)
    rq04_box = save_boxplot_two_groups(
        df, "comments", plots_dir,
        fname="rq04_box_comments.png",
        ylabel="Comentários",
        title="RQ04 — interações (MERGED vs CLOSED)"
    )

    # RQ05 — Tamanho × nº de revisões: scatter additions × reviews (1 gráfico)
    rq05_scatter = save_scatter(
        df, "additions", "reviews", plots_dir,
        fname="rq05_scatter_additions_reviews.png",
        xlabel="Linhas adicionadas", ylabel="Revisões",
        title="RQ05 — additions × reviews", logx=True, trendline=True
    )

    # RQ06 — Tempo × nº de revisões: scatter hours × reviews (1 gráfico)
    rq06_scatter = save_scatter(
        df, "hours_to_last_status", "reviews", plots_dir,
        fname="rq06_scatter_hours_reviews.png",
        xlabel="Horas até última ação", ylabel="Revisões",
        title="RQ06 — tempo × reviews", logx=True, trendline=True
    )

    # RQ07 — Descrição × nº de revisões: scatter body_chars × reviews (1 gráfico)
    rq07_scatter = save_scatter(
        df, "body_chars", "reviews", plots_dir,
        fname="rq07_scatter_bodychars_reviews.png",
        xlabel="Body chars (tamanho do texto)", ylabel="Revisões",
        title="RQ07 — descrição × reviews", logx=True, trendline=True
    )

    # RQ08 — Interações × nº de revisões: scatter participants × reviews (1 gráfico)
    rq08_scatter = save_scatter(
        df, "participants", "reviews", plots_dir,
        fname="rq08_scatter_participants_reviews.png",
        xlabel="Participantes", ylabel="Revisões",
        title="RQ08 — interações × reviews", logx=False, trendline=True
    )

    # ---------- Relatório S03 (curto) ----------
    def fmt_p(p):
        if pd.isna(p): return "NA"
        if p < 0.001: return "< 0.001"
        return f"{p:.4f}"

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    top_mw = mw_df.head(6)
    top_corr = corr_df.head(8)
    mw_bullets = "\n".join([
        f"- **{r.metric}**: med(M)={r.median_merged}, med(C)={r.median_closed}, U={int(r.U)}, p={fmt_p(r.p_value)}, r_rb={r.rank_biserial_r:.3f}"
        for r in top_mw.itertuples()
    ])
    corr_bullets = "\n".join([
        f"- **{r.var_x} × {r.var_y}**: ρ={r.spearman_rho:.3f}, p={fmt_p(r.p_value)} (n={int(r.n)})"
        for r in top_corr.itertuples()
    ])

    md = dedent(f"""
    # LAB03 — Sprint 3: Análises Estatísticas e Visualizações (versão com 1 gráfico por RQ)
    Gerado em {now}.

    ## Testes (Mann–Whitney U; MERGED vs CLOSED)
    {mw_bullets if mw_bullets else "- Sem diferenças significativas nas top métricas."}

    ## Correlações (Spearman)
    {corr_bullets if corr_bullets else "- Sem correlações significativas nas top combinações."}

    ## Gráficos por RQ (arquivos gerados)
    - RQ01: {os.path.basename(rq01_box)}
    - RQ02: {os.path.basename(rq02_box)}
    - RQ03: {os.path.basename(rq03_box)}
    - RQ04: {os.path.basename(rq04_box)}
    - RQ05: {os.path.basename(rq05_scatter)}
    - RQ06: {os.path.basename(rq06_scatter)}
    - RQ07: {os.path.basename(rq07_scatter)}
    - RQ08: {os.path.basename(rq08_scatter)}

    > Pasta de figuras: `{os.path.basename(plots_dir)}/`
    """).strip("\n")

    report_md = f"{args.out_prefix}_report.md"
    with open(report_md, "w", encoding="utf-8") as f:
        f.write(md)

    print("OK")
    print("Relatório:", report_md)
    print("CSV testes:", mw_csv, "|", corr_csv)
    print("Figuras em:", plots_dir)

if __name__ == "__main__":
    main()
