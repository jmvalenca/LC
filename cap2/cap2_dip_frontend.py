import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    from cap2_dip_backend import (
        disjuncao_exemplo, fracamente_convexo, modelos_M, modelos_eta, mostra_pontos,
    )


@app.cell
def _():
    mo.md(r"""
    # Cap. 2 · Programação Inteira Disjuntiva (DIP)

    Exemplo da secção «Programação Inteira Disjuntiva» do *Capítulo 2: Programação com Restrições*.

    Uma disjunção $\eta \equiv \varphi^{(1)} \vee \cdots \vee \varphi^{(m)}$, com
    $\varphi^{(k)} \equiv C^{(k)} x \le c_0^{(k)}$ e $x \in \mathbb{N}^n$, é convertida no
    problema conjuntivo (formulação de Balas)

    $$
    \mathcal{M} \;\equiv\; \Big(\textstyle\sum_{k} y^{(k)} = 1\Big) \;\wedge\;
    \bigwedge_{k} \big(C^{(k)} x^{(k)} \le c_0^{(k)}\, y^{(k)}\big) \;\wedge\; \big(x^{(k)}, y^{(k)} \ge 0\big),
    \qquad x = \textstyle\sum_k x^{(k)} .
    $$

    A construção é correta quando cada $\varphi^{(k)}$ é **fracamente convexa**
    (alguma linha de $C^{(k)}$ tem todos os coeficientes positivos): com $y^{(k)} = 0$
    essa linha força $x^{(k)} = 0^n$.

    O notebook enumera (com CP-SAT) os valores de $x$ admitidos por $\mathcal{M}$ numa caixa
    $[0, B]^n$ e compara-os com os modelos de $\eta$ calculados diretamente.
    """)
    return


@app.cell
def _():
    exemplo_ui = mo.ui.dropdown(
        ["1D: (x ≤ 2) ∨ (5 ≤ x ≤ 7)", "2D: (x₁+x₂ ≤ 3) ∨ (x₁+x₂ ≤ 10 ∧ x₁ ≥ 4 ∧ x₂ ≥ 4)"],
        value="1D: (x ≤ 2) ∨ (5 ≤ x ≤ 7)", label="exemplo")
    retirar_ui = mo.ui.checkbox(
        value=False,
        label="retirar do 2.º disjunto a linha positiva (deixa de ser fracamente convexo)")
    B_ui = mo.ui.slider(5, 15, value=10, label="caixa de enumeração B")
    mo.vstack([exemplo_ui, retirar_ui, B_ui])
    return B_ui, exemplo_ui, retirar_ui


@app.cell
def _(exemplo_ui, retirar_ui):
    n, disjuntos = disjuncao_exemplo(exemplo_ui.value, retirar_ui.value)
    convexidade = [fracamente_convexo(C) for C, _ in disjuntos]
    return convexidade, disjuntos, n


@app.cell
def _(B_ui, disjuntos, n):
    B = B_ui.value

    eta = modelos_eta(disjuntos, n, B)
    M = modelos_M(disjuntos, n, B)
    return B, M, eta


@app.cell
def _(B, M, convexidade, disjuntos, eta, n):
    linhas_disj = "\n".join(
        f"| $\\varphi^{{({k + 1})}}$ | {C.tolist()} | {c0.tolist()} | {'sim' if fc else '**não**'} |"
        for k, ((C, c0), fc) in enumerate(zip(disjuntos, convexidade)))
    iguais = eta == M
    mo.md(rf"""
    | disjunto | $C^{{(k)}}$ | $c_0^{{(k)}}$ | fracamente convexo |
    |---|---|---|---|
    {linhas_disj}

    **Modelos de $\eta$** em $[0,{B}]^{n}$: {mostra_pontos(eta)}

    **Valores de $x$ admitidos por $\mathcal{{M}}$:** {mostra_pontos(M)}

    **Coincidem?** {"sim ✓" if iguais else "**não** ✗"}
    {"" if iguais else f"— pontos a mais em $\\mathcal{{M}}$: {mostra_pontos(M - eta)}"}
    """)
    return


if __name__ == "__main__":
    app.run()
