# Teoría de colas: dimensionamiento de un call center (modelo M/M/c)

Trabajo desarrollado en el curso **Investigación de Operaciones II** de la carrera de Ingeniería Civil Industrial (Universidad Central de Chile, 2026). Analiza un centro de atención telefónica con teoría de colas, diagnostica por qué no cumple su meta de servicio y compara dos alternativas de mejora para recomendar una.

![Espera promedio en cola por escenario](img/comparacion_wq.png)

## El problema

La empresa **TeleCom** (caso académico) atiende llamadas con 3 operadores. El área de calidad detectó que en horas punta los clientes esperan más de 3 minutos antes de ser atendidos, y la meta es bajar de ese valor.

| Parámetro | Valor |
|---|---|
| Tasa de llegada (λ) | 36 llamadas/hora |
| Tasa de servicio por operador (μ) | 12 llamadas/hora (5 min por llamada) |
| Operadores (c) | 3 |
| Meta de calidad | Espera en cola Wq < 3 min |

La gerencia propone dos alternativas:

- **Escenario A:** incorporar un cuarto operador (c = 4).
- **Escenario B:** capacitar al personal para bajar la atención a 4 minutos (μ = 15 llamadas/hora).

## Modelo

El sistema se representa como una cola **M/M/c/∞/∞/FIFO** en notación de Kendall: llegadas Poisson, tiempos de servicio exponenciales, c servidores en paralelo con una cola única, capacidad y población ilimitadas, y atención por orden de llegada.

### Fórmulas utilizadas

Con carga ofrecida $a = \lambda/\mu$ y utilización $\rho = \lambda/(c\mu)$, el sistema tiene estado estable solo si $\rho < 1$. En ese caso:

$$P_0 = \left[\sum_{n=0}^{c-1}\frac{a^n}{n!} + \frac{a^c}{c!\,(1-\rho)}\right]^{-1}$$

$$P_W = \frac{a^c}{c!\,(1-\rho)}\,P_0 \qquad \text{(probabilidad de esperar, fórmula C de Erlang)}$$

$$L_q = P_W\,\frac{\rho}{1-\rho} \qquad W_q = \frac{L_q}{\lambda} \qquad W = W_q + \frac{1}{\mu} \qquad L = \lambda W$$

## Resultados

En el sistema actual, $\rho = 36/(3 \cdot 12) = 1$: la capacidad de atención es exactamente igual a la demanda. No existe estado estable, de modo que $P_0 \to 0$ y la cola y los tiempos de espera crecen sin límite mientras dura la hora punta. El problema es de capacidad, no puntual.

| Métrica | Actual (c=3, 5 min) | Escenario A (c=4, 5 min) | Escenario B (c=3, 4 min) |
|---|---|---|---|
| Utilización ρ | 1,00 | 0,75 | 0,80 |
| P₀ | → 0 | 0,0377 | 0,0562 |
| Probabilidad de esperar P_W | → 100 % | 50,9 % | 64,7 % |
| Llamadas en cola L_q | → ∞ | 1,53 | 2,59 |
| Llamadas en el sistema L | → ∞ | 4,53 | 4,99 |
| **Espera en cola W_q** | **→ ∞** | **2,55 min** | **4,31 min** |
| Tiempo en el sistema W | → ∞ | 7,55 min | 8,31 min |
| ¿Cumple la meta (< 3 min)? | No | **Sí** | No |

## Recomendación

Se recomienda el **escenario A: incorporar un cuarto operador en horas punta**.

- Es la única alternativa que deja la espera promedio bajo los 3 minutos (2,55 min).
- Con una utilización de 75 % queda un margen de 25 % para absorber peaks de llamadas.
- Baja la proporción de clientes que deben esperar a cerca de la mitad, frente al 65 % del escenario B.

La capacitación (escenario B) mejora el sistema pero no alcanza la meta por sí sola. Conviene implementarla en paralelo, como holgura frente al crecimiento de la demanda.

## Reproducir los cálculos

El script [`colas_mmc.py`](colas_mmc.py) implementa las fórmulas M/M/c con la biblioteca estándar de Python y genera la tabla anterior.

```bash
python colas_mmc.py             # imprime la tabla comparativa
pip install matplotlib
python colas_mmc.py --grafico   # además genera img/comparacion_wq.png
```

## Contenido del repositorio

| Archivo | Descripción |
|---|---|
| `README.md` | Resumen del caso, el modelo y los resultados |
| `colas_mmc.py` | Cálculo de las métricas M/M/c y gráfico comparativo |
| `docs/Informe_Teoria_de_Colas_TeleCom.pdf` | Informe completo entregado en el curso |
| `img/comparacion_wq.png` | Gráfico de espera en cola por escenario |

## Herramientas

- Teoría de colas (modelo M/M/c, fórmula C de Erlang, ley de Little)
- Python 3 y matplotlib
- Microsoft Word para el informe

## Lo que aprendí

- A identificar un modelo de colas a partir de la descripción de un proceso real y a justificar cada supuesto de la notación de Kendall.
- Que una utilización del 100 % no es eficiencia sino inestabilidad: sin capacidad sobrante, la variabilidad de las llegadas genera colas que no se recuperan.
- A comparar alternativas con métricas cuantitativas (W_q, P_W, ρ) frente a una meta de servicio concreta, antes de invertir en ellas.
- Que reducir el tiempo de servicio y agregar capacidad no tienen el mismo efecto: con la misma demanda, un servidor más bajó la espera bastante más que un servicio 20 % más rápido.

## Referencias

- Hillier, F. S., y Lieberman, G. J. (2010). *Introducción a la investigación de operaciones* (9.ª ed.). McGraw-Hill.
- Taha, H. A. (2012). *Investigación de operaciones* (9.ª ed.). Pearson Educación.
- Winston, W. L. (2005). *Investigación de operaciones: aplicaciones y algoritmos* (4.ª ed.). Thomson Learning.

---

**Walter Lobos Cárdenas** · Estudiante de Ingeniería Civil Industrial, Universidad Central de Chile
