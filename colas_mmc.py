"""
Modelo de colas M/M/c aplicado al caso TeleCom (call center).

Reproduce los cálculos del informe: sistema actual (c=3), escenario A
(cuarto operador) y escenario B (atención de 4 minutos).
Solo usa la biblioteca estándar; matplotlib es opcional para el gráfico.

Uso:
    python colas_mmc.py            # imprime la tabla de resultados
    python colas_mmc.py --grafico  # además guarda img/comparacion_wq.png
"""
import math
import sys


def mmc(lam, mu, c):
    """Métricas de un sistema M/M/c en estado estable (tasas por hora)."""
    a = lam / mu                # carga ofrecida (Erlang)
    rho = lam / (c * mu)        # utilización por servidor
    if rho >= 1:
        # Sin estado estable: la cola crece sin límite.
        inf = math.inf
        return dict(c=c, ts=60 / mu, rho=rho, P0=0.0, Pw=1.0,
                    Lq=inf, L=inf, Wq=inf, W=inf)
    suma = sum(a**n / math.factorial(n) for n in range(c))
    ultimo = a**c / (math.factorial(c) * (1 - rho))
    P0 = 1 / (suma + ultimo)
    Pw = ultimo * P0                    # fórmula C de Erlang
    Lq = Pw * rho / (1 - rho)
    Wq = Lq / lam                       # Little: Lq = λ·Wq
    W = Wq + 1 / mu
    L = lam * W                         # Little: L = λ·W
    return dict(c=c, ts=60 / mu, rho=rho, P0=P0, Pw=Pw,
                Lq=Lq, L=L, Wq=Wq * 60, W=W * 60)   # tiempos en minutos


ESCENARIOS = {
    "Actual (c=3, 5 min)": (36, 12, 3),
    "A: 4 operadores": (36, 12, 4),
    "B: atención 4 min": (36, 15, 3),
}


def fmt(x, dec=2, suf=""):
    return "∞" if math.isinf(x) else f"{x:.{dec}f}{suf}"


def main():
    res = {k: mmc(*v) for k, v in ESCENARIOS.items()}
    filas = [
        ("Operadores (c)", lambda r: str(r["c"])),
        ("Tiempo de atención", lambda r: fmt(r["ts"], 0, " min")),
        ("Utilización ρ", lambda r: fmt(r["rho"])),
        ("P0", lambda r: fmt(r["P0"], 4)),
        ("Prob. de esperar Pw", lambda r: fmt(r["Pw"] * 100, 2, " %")),
        ("Llamadas en cola Lq", lambda r: fmt(r["Lq"])),
        ("Llamadas en sistema L", lambda r: fmt(r["L"])),
        ("Espera en cola Wq", lambda r: fmt(r["Wq"], 2, " min")),
        ("Tiempo en sistema W", lambda r: fmt(r["W"], 2, " min")),
    ]
    ancho = 24
    print("Métrica".ljust(ancho) + "".join(k.rjust(22) for k in res))
    for nombre, f in filas:
        print(nombre.ljust(ancho) + "".join(f(r).rjust(22) for r in res.values()))

    meta = 3.0
    print(f"\nMeta de calidad: Wq < {meta} min")
    for k, r in res.items():
        ok = "cumple" if r["Wq"] < meta else "no cumple"
        print(f"  {k}: {ok}")

    if "--grafico" in sys.argv:
        grafico(res, meta)


def grafico(res, meta):
    import matplotlib.pyplot as plt

    nombres = [k for k, r in res.items() if not math.isinf(r["Wq"])]
    valores = [res[k]["Wq"] for k in nombres]
    colores = ["#2a7ab0" if v < meta else "#c0504d" for v in valores]
    fig, ax = plt.subplots(figsize=(7, 3.6), dpi=150)
    barras = ax.bar(nombres, valores, color=colores, width=0.55)
    ax.axhline(meta, color="#444", linestyle="--", linewidth=1)
    ax.text(0.5, meta + 0.08, "Meta: 3 min", ha="center", fontsize=9, color="#444")
    for b, v in zip(barras, valores):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.08, f"{v:.2f} min",
                ha="center", fontsize=10)
    ax.set_ylabel("Espera promedio en cola Wq (min)")
    ax.set_title("TeleCom: espera en cola por escenario\n(el sistema actual, con ρ = 1, no tiene estado estable)",
                 fontsize=10)
    ax.set_ylim(0, max(valores) * 1.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("img/comparacion_wq.png")
    print("\nGráfico guardado en img/comparacion_wq.png")


if __name__ == "__main__":
    main()
