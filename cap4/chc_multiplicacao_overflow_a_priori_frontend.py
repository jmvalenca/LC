import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")

with app.setup:
    import marimo as mo
    from chc_multiplicacao_overflow_a_priori_backend import (
        L, cfa, chc_system, contraexemplo, resolve, verifica_modelo,
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # CHC's para a "Multiplicação de inteiros com erros" — overflow testado a priori (z3 / Spacer)

    Este notebook codifica em **z3** os dois sistemas de CHC's do Capítulo 4 (3ª parte),
    secção *"CHCs e CFAs"*, para o CFA do exemplo *"Multiplicação de inteiros com erros"* da 2ª parte,
    com $L = 2^{16}-1 = 65535$, numa **variante em que o overflow é testado a priori**:
    `do` só passa o controlo a `even`/`odd` se o passo seguinte não exceder $L$; caso contrário
    o controlo vai diretamente de `do` para `error`.

    | ramo | guarda |
    |---|---|
    | `(do,even)` | $y\neq 0 \land \mathit{even}(y) \land 2x \le L$ |
    | `(do,odd)` | $y\neq 0 \land \mathit{odd}(y) \land x + z \le L$ |
    | `(do,error)` *(novo)* | $y\neq 0 \land \big((\mathit{even}(y) \land 2x > L) \lor (\mathit{odd}(y) \land x+z > L)\big)$ |
    | `(even,do)`, `(odd,do)` | $\mathtt{True}$ |
    | `(do,stop)` | $y = 0$ |

    Os ramos `(even,error)` e `(odd,error)` desaparecem: ficam **7 ramos**. Assim nenhuma variável
    chega a exceder $L$ (os valores ficam sempre representáveis), ao contrário da versão
    original, onde o overflow só é detetado depois de acontecer.

    * **orientado às pré-condições** — incógnitas $P_\ell$, uma CHC por ramo $(\ell,\ell')$:
      $\;\models\;\mathsf{T}_\ell(\mathsf{X},\mathsf{X}')\land \mathsf{sw}_{\ell,\ell'}(\mathsf{X}')\land P_\ell(\mathsf{X}) \to P_{\ell'}(\mathsf{X}')$
    * **orientado às pós-condições** — incógnitas $Q_\ell$, uma CHC por ramo $(\ell',\ell)$:
      $\;\models\;\mathsf{T}_\ell(\mathsf{X},\mathsf{X}')\land \mathsf{sw}_{\ell',\ell}(\mathsf{X})\land Q_{\ell'}(\mathsf{X}) \to Q_{\ell}(\mathsf{X}')$

    mais as CHC's de `system`, `stop` ($\neg\varphi\land\cdot\to\mathtt{False}$) e `error` ($\cdot\to\mathtt{False}$).
    Pelo texto, *existe modelo* $\iff$ o CFA é **parcialmente correto e seguro**.

    As variáveis são inteiros matemáticos (`Int`); o `overflow` é testado a priori, em `do`,
    pelas condições $2x > L$ (passo `even`) e $x + z > L$ (passo `odd`).

    O `havoc(a,b)` gera inteiros positivos representáveis, $0 \le a, b \le L$, de acordo com o
    enunciado ("multiplicação de dois inteiros positivos").

    * **Sem mais restrições nas entradas**, o Spacer encontra rapidamente a violação (**unsat**), e o
      notebook mostra um contra-exemplo concreto.
    * **Com a pré-condição adicional** $a\cdot b \le L$, o sistema tem modelo, mas o
      Spacer não o encontra dentro do tempo limite: a aritmética é não-linear ($a\cdot b$ e o
      invariante $z + x\cdot y = a\cdot b$). Por isso o notebook **verifica um modelo candidato**:
      dá interpretações explícitas às variáveis de predicado e prova com z3 que cada CHC é válida.
    """)
    return


@app.cell(hide_code=True)
def _():
    restr_ui = mo.ui.checkbox(value=False, label="restringir as entradas: a·b ≤ L")
    spacer_ui = mo.ui.checkbox(value=False, label="com a restrição, tentar também o Spacer (timeout de 20 s por sistema)")
    run_ui = mo.ui.run_button(label="Resolver os dois sistemas")
    mo.vstack([mo.md("### Parâmetros  (L = 2¹⁶ − 1 = 65535)"), restr_ui, spacer_ui, run_ui])
    return restr_ui, run_ui, spacer_ui


@app.cell
def _(restr_ui):
    M = cfa(restringir=restr_ui.value)
    return (M,)


@app.cell(hide_code=True)
def _(M):
    def _show(ab):
        _, _cl, _, _nm = chc_system(M, ab)
        return mo.md("```\n" + "\n\n".join(f"[{n}]\n{c}" for n, c in zip(_nm, _cl)) + "\n```")

    mo.accordion({
        "CHC's — abordagem orientada às pré-condições (P_ℓ)": _show("pre"),
        "CHC's — abordagem orientada às pós-condições (Q_ℓ)": _show("post"),
    })
    return


@app.cell
def _(M, restr_ui, run_ui, spacer_ui):
    mo.stop(not run_ui.value, mo.md("_Carregue em **Resolver os dois sistemas**._"))
    resultados = {}
    _cex = None
    for _ab in ("pre", "post"):
        _r = {}
        if not restr_ui.value:
            _r = resolve(M, _ab)
            if _r["res"] == "unsat":
                # o contra-exemplo é uma execução do CFA, logo é o mesmo nas duas abordagens
                if _cex is None:
                    _cex = contraexemplo(M)
                _r["cex"] = _cex
        else:
            if spacer_ui.value:
                _r = resolve(M, _ab, timeout_ms=20_000, sementes=range(1))
            _r["certificado"] = verifica_modelo(M, _ab)
        resultados[_ab] = _r
    return (resultados,)


@app.cell(hide_code=True)
def _(resultados):
    _blocos = []
    for _ab, _nome in (("pre", "pré-condições (P_ℓ)"), ("post", "pós-condições (Q_ℓ)")):
        _r = resultados[_ab]
        _out = [mo.md(f"### Abordagem orientada às {_nome}")]
        if "res" in _r:
            _out.append(mo.md(f"Spacer: **{_r['res']}** ({_r['tempo']:.1f} s, semente {_r['semente']}), com L = {L}."))
        if _r.get("res") == "unsat":
            _c = _r.get("cex")
            _out.append(mo.md("Não existe modelo, logo o CFA **não** é parcialmente correto e seguro."))
            if _c and _c["estados"]:
                _out.append(mo.md("Contra-exemplo (BMC sobre o CFA): `" + " → ".join(_c["path"]) + "`  \n"
                                  "_Cada linha dá os valores à entrada do local; a 1ª linha é o "
                                  "estado antes do `havoc(a,b)`._"))
                _out.append(mo.ui.table(_c["estados"], selection=None))
        if "certificado" in _r:
            _linhas, _C = _r["certificado"]
            _ok = all(l["válida"] for l in _linhas)
            _letra = "P" if _ab == "pre" else "Q"
            _out.append(mo.md(
                "**Verificação do modelo candidato:** "
                + ("todas as CHC's são válidas, logo **existe modelo** e o CFA é parcialmente correto e seguro."
                   if _ok else "há CHC's que falham (ver tabela).")))
            _out.append(mo.ui.table(_linhas, selection=None))
            _out.append(mo.md("Modelo candidato:\n```\n" +
                              "\n".join(f"{_letra}_{l} := {f}" for l, f in _C.items()) + "\n```"))
        _blocos.append(mo.vstack(_out))
    mo.vstack(_blocos)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Resultados de referência (L = 65535, overflow testado a priori)

    | entradas | pré-condições | pós-condições | interpretação |
    |---|---|---|---|
    | `havoc(a,b)` com `0 ≤ a, b ≤ L` (inteiros positivos representáveis) | Spacer: **unsat** | Spacer: **unsat** | `error` é alcançável pelo ramo `(do,error)`, por ex. `a > L/2` e `b` par; o programa **não** é parcialmente correto e seguro |
    | idem, e ainda `a·b ≤ L` | modelo verificado (10 CHC's válidas) | modelo verificado (10 CHC's válidas) | **parcialmente correto e seguro**; o invariante-chave é `z + x·y = a·b` |

    Com a restrição, o Spacer devolve `unknown` (timeout), por causa da aritmética não-linear.
    A existência de modelo fica provada pela verificação explícita do modelo candidato.

    **Porque é que o modelo funciona.** Em `do` tem-se `z + x·y = a·b ≤ L`, com `x, y, z ≥ 0`.
    Se `y` é par e não nulo, `y ≥ 2`, logo `2x ≤ x·y ≤ L`; se `y` é ímpar, `y ≥ 1`, logo
    `x + z ≤ x·y + z = a·b ≤ L`. Portanto a guarda de `(do,error)` é sempre falsa e `error` nunca
    é alcançado. Em `stop`, `y = 0` dá `z = a·b`, que é `φ`.

    **Diferença em relação à versão original.** Na versão original o teste é feito *a posteriori*
    (`(even,error)`, `(odd,error)` com `x > L ∨ z > L`), o que pressupõe que os valores acima de
    `L` existem, isto é, inteiros matemáticos. Aqui o teste é feito *a priori*, e por isso todos os
    valores calculados ficam em `[0, L]`, como num programa real com inteiros de 16 bits.
    Os contra-exemplos também mudam: a violação é agora `system → do → error`, num passo a menos.
    """)
    return


if __name__ == "__main__":
    app.run()
