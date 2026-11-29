# Capítulo 5 — Sistemas Híbridos

Notebooks [marimo](https://marimo.io) com os exemplos do capítulo. Todos usam o Z3 (`z3-solver`) e `matplotlib`.

| notebook | conteúdo |
|---|---|
| `cap5_discretizacao.py` | as quatro formas de discretização de fluxos; sondas de lógica (LRA vs. NRA); região admitida pela forma 4 vs. solução exata; correção e perda de precisão |
| `cap5_termostato.py` | o autómato *Termostato*: trajetória exata, FOTS com fluxos discretizados, BMC, invariante $18\le x\le 22$ por indução, traços não divergentes e latência $\lambda$ |
| `cap5_contador.py` | o autómato *Contador*: FOTS, traços livres e invariante $0\le c\le\tau$ |
| `cap5_bouncing_ball.py` | trajetórias de Zenão: a *bouncing ball*, limite dos instantes de impacto, BMC não linear e as correções com momento mínimo $\rho$ e latência $\lambda$ |
| `cap5_composicao.py` | composição genérica $\mathcal A_0\otimes\mathcal A_1$ (sincronismos *untimed*, *timed* e *mixed*), aplicada ao termostato ⊗ contador: equivalência com o FOTS do capítulo, BMC, invariantes e energia consumida |

Para abrir um notebook:

```bash
pip install marimo z3-solver matplotlib
marimo edit cap5/cap5_termostato.py
```
