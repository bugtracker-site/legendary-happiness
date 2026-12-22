# REPORT.md — Prueba del puente grafo → Quint → Rust

Fecha: 2026-12-22. Resultado: **PASA (10/10 comprobaciones)** en dos ejecuciones de GitHub Actions.

## 1. Resultados y evidencia

- [Ejecución 1 — SUCCESS](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51179730731), commit `90352ced8b57c73806ede74523637e1cf0d2260d`.
- [Ejecución 2 — SUCCESS](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51179783760), commit `555c2fda55e94aa1a58bfc6d9dc6419130847198`.
- [Log ejecución 2](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51179783760/job/158070980794).
- [Artefacto original ejecución 1](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51179730731/artifacts/17598521428).
- [Artefacto original ejecución 2](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51179783760/artifacts/17598002207).

| ID | Estado | Tiempo 1 (s) | Tiempo 2 (s) | Línea de log (ejecución 2, UTC) |
|---|---|---:|---:|---|
| P1 | PASA | 23.88 | 23.17 | 21:55:36.4664025 RESULT P1 PASA |
| P2 | PASA | 0.00 | 0.00 | 21:55:36.4676684 RESULT P2 PASA |
| P3 | PASA | 0.28 | 0.20 | 21:55:36.6703079 RESULT P3 PASA |
| P4 | PASA | 0.29 | 0.21 | 21:55:36.8772132 RESULT P4 PASA |
| P5a | PASA | 0.00 | 0.00 | 21:55:36.8773281 RESULT P5a PASA |
| P5b | PASA | 0.28 | 0.10 | 21:55:36.9742184 RESULT P5b PASA |
| P6 | PASA | 0.85 | 0.21 | 21:55:37.1824742 RESULT P6 PASA |
| P7 | PASA | 0.00 | 0.00 | 21:55:37.1828078 RESULT P7 PASA |
| P8 | PASA | 0.70 | 0.49 | 21:55:37.6685682 RESULT P8 PASA |
| P9 | PASA | 6.26 | 4.37 | 21:55:42.0416834 RESULT P9 PASA |

TLC: 2113 estados generados, 352 distintos, 0 pendientes en el modelo original; 1213 generados, 202 distintos y 0 pendientes en P9. Sin violación de invariantes. Rust reprodujo los siete pasos del escenario sin alterar la tabla. Cada ejecución comparó 100 trazas de 20 pasos (2000 transiciones) y P8 comparó otras 10 trazas de 20 pasos por left.

Extractos de evidencia de la ejecución 2:

~~~
21:55:20.9895549Z 2113 states generated, 352 distinct states found, 0 states left on queue.
21:55:36.4663692Z TRACE COMPARISON 100 traces 2000 steps
21:55:36.5732509Z REJECTED root/g2/d (double) | rule: y = 2 * x | input: right 1 | root__g2__d__out__y: expected 2, got 3
21:55:36.7780787Z REJECTED root/g2/a (accum) | rule: if total + v <= limit: total = total + v, accepted = true; else total unchanged, accepted = false | input: right 2 | root__g2__a__out__accepted: expected false, got true
21:55:36.8772949Z REJECTED NODO DESCONOCIDO | scope: graph.json not allowed for double | input: proposal
21:55:36.8773666Z REJECTED double | node purity: forbidden operation | input: source
21:55:37.1827584Z REJECTED incompatible connection root/g1/d/out/y (int) -> root/g1/a/in/v (text)
21:55:41.9268694Z 1213 states generated, 202 distinct states found, 0 states left on queue.
~~~

P2 confirmó identidad byte a byte de bridge.qnt, connect.rs, main.rs y map.json. P6 verificó la conservación del comentario manual y volvió a comparar el escenario y las trazas. P8 confirmó 200 pasos de aislamiento; P9 renombró las definiciones e instancias y usó límites 8 y 3, sin modificar el generador.

## 2. Archivos (git ls-files, ejecución 2)

~~~
.github/workflows/check.yml
Cargo.lock
Cargo.toml
README.md
REPORT.md
graph.json
nodes/accum.rs
nodes/double.rs
scenario.json
tests/cases/cases.json
tests/run_cases.py
tools/check.py
tools/generate.py
~~~

Los cuatro archivos de generated/ se regeneran en CI y están incluidos en el artefacto, no versionados manualmente.

## 3. Historial (git log --stat en ejecución 2)

~~~
commit 555c2fda55e94aa1a58bfc6d9dc6419130847198
Author: BugTracker.site <156546604+bugtracker-site@users.noreply.github.com>
Date:   Tue Dec 22 17:54:40 2026 -0400

    Activar CI mediante un commit de documentación

 README.md | 1 +
 1 file changed, 1 insertion(+)

commit 90352ced8b57c73806ede74523637e1cf0d2260d
Author: BugTracker.site <156546604+bugtracker-site@users.noreply.github.com>
Date:   Tue Dec 22 17:54:06 2026 -0400

    Implementar prueba del puente grafo Quint Rust y CI P1-P9

 .github/workflows/check.yml |  42 +++++++++++
 Cargo.lock                  |   7 ++
 Cargo.toml                  |   8 +++
 README.md                   |   9 ++-
 REPORT.md                   |   4 ++
 graph.json                  | 132 ++++++++++++++++++++++++++++++++++
 nodes/accum.rs              |   7 ++
 nodes/double.rs             |   3 +
 scenario.json               |  51 +++++++++++++
 tests/cases/cases.json      |  56 +++++++++++++++
 tests/run_cases.py          | 158 ++++++++++++++++++++++++++++++++++++++++
 tools/check.py              |  67 +++++++++++++++++
 tools/generate.py           | 172 ++++++++++++++++++++++++++++++++++++++++++++
 13 files changed, 715 insertions(+), 1 deletion(-)

commit 89ea5c021f1bd0932077874a2aec9f54a7b943c0
Author: BugTracker.site <156546604+bugtracker-site@users.noreply.github.com>
Date:   Tue Dec 22 11:11:59 2026 -0400

    Initial commit

 README.md | 1 +
 1 file changed, 1 insertion(+)
~~~

Este informe se publica mediante un commit documental posterior; el historial anterior corresponde exactamente al código ejecutado.

## 4. Desviaciones y límites

- Se utilizó legendary-happiness, indicado por el usuario, en lugar de prueba-puente.
- generated/ se reconstruye en CI; el artefacto incluye el modelo, Rust generado, adaptador Connect y mapa.
- Se intentó Quint Connect 0.1.2 en un crate temporal. Su adaptador no compiló por falta de la dependencia anyhow (E0433); se aplicó la alternativa de lectura ITF prevista, usando Python estándar. No se afirma que Quint Connect haya funcionado.
- La gramática del generador admite el subconjunto de reglas y tipos de este experimento; la compuerta de pureza es restrictiva, no un analizador general de Rust ni una garantía de seguridad ante cualquier código hostil.
- TLC verifica los invariantes del modelo Quint para el dominio de entradas del experimento; la equivalencia con Rust está probada por las trazas ejecutadas, no por una demostración exhaustiva de Rust.

## 5. Trabajo adicional

Commit documental para activar CI cuando la primera ejecución aún no aparecía; produjo una segunda ejecución exitosa. Publicación de las evidencias descargadas en este informe. Ningún otro cambio funcional ajeno a la prueba.

## 6. Intentos fallidos y correcciones

- GitHub API 403: el repositorio no estaba autorizado en la instalación del conector. El usuario concedió acceso y se publicó el código con un commit que contiene los archivos y el workflow.
- Quint Connect: cargo test terminó con código 101 en ambas ejecuciones. Log de ejecución 2 a las 21:55:35.7501954Z: `error[E0433]: cannot find module or crate anyhow in this scope`. La comparación alternativa ITF sí pasó 100 trazas y 2000 pasos por ejecución.
- La descarga del log antes de que terminara Actions no estaba disponible; se recuperó al finalizar.

## 7. Parches específicos del ejemplo

No se alteraron las reglas, los límites originales, el escenario ni las entradas de prueba para hacerlas pasar. Los nodos editables implementan las reglas concretas del ejemplo. Las mutaciones se realizan en copias o se restauran; P7 y P8 comprueban las rutas fijas especificadas. El generador usa datos del grafo y no contiene los nombres de las definiciones/instancias ni los límites concretos.

## 8. Versiones y duración

- Quint 0.35.0.
- Java Temurin 21.0.13.1+2 (LTS).
- Rust 1.100.1 (20ddd0171, 2026-11-25).
- Cargo 1.100.1 (3acc79c0c, 2026-11-05).
- Python 3.14.4.
- Quint Connect 0.1.2 (intento fallido).
- Apalache 0.62.4, invocado por Quint para TLC.
- Ejecución 1: aproximadamente 41.2 segundos entre primera y última línea del log.
- Ejecución 2: aproximadamente 46.3 segundos entre primera y última línea del log.
- Duraciones por prueba: tabla de la sección 1.

## 9. Variables ITF observadas

~~~
root__out__right_accepted
root__g2__a__out__accepted
root__out__right_total
root__g2__a__out__total
last_port
root__g2__a__state__total
last_value
root__out__left_accepted
root__g1__d__out__y
root__g1__a__out__accepted
root__g1__a__out__total
root__g1__a__state__total
root__out__left_total
root__g2__d__out__y
~~~

Conclusión: PASA la prueba experimental solicitada, con la comparación ITF alternativa documentada.
