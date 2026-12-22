# REPORT.md — Ronda 2: que el control sea confiable

Fecha: 2026-12-22. Rama: ronda-2. Resultado: **R1–R7 PASA**, con los tres PR abiertos y no fusionados. La ejecución de la suite tras corregir el generador es SUCCESS.

## 1. Resultados

- [Ejecución final SUCCESS](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51185383256), commit `8752eae70024fd1289ccf1d0f2f282d19389bc07`, [log del job](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51185383256/job/158090408746).
- [Primera ejecución FALLA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51184467397), commit `db403e1129daaebf667745c41bc95d27530c1888`.
- [Artefacto generado de la ejecución final](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51185383256/artifacts/17599748673).

| ID | Estado | Evidencia UTC |
|---|---|---|
| R1 | PASA | [22:23:31.0029947 RESULT R1 PASA 24.67s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51185383256/job/158090408746) |
| R2 | PASA | [22:25:51.8280280 RESULT R2 PASA 140.82s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51185383256/job/158090408746) |
| R3 | PASA | [22:25:51.8286190 RESULT R3 PASA 0.00s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51185383256/job/158090408746) |
| R4 | PASA | [22:25:53.5032333 RESULT R4 PASA 1.67s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51185383256/job/158090408746) |
| R5 | PASA | PR #1 verde, #2 y #3 rojos por alcance; enlaces y logs debajo |
| R6 | PASA | [22:25:53.5036863 RESULT R6 PASA 0.00s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51185383256/job/158090408746) |
| R7 | PASA | [22:25:54.2348988 RESULT R7 PASA 0.73s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51185383256/job/158090408746) |

### R1 — Modelo, nodos aislados y recorrido

TLC exploró 91 estados distintos, sin violación del invariante. Las 41 combinaciones aisladas de share y las 147 de accum pasaron en Quint. El recorrido fijo pasó y también las 100 ejecuciones Rust de 20 pasos (2000 pasos), comparadas con la composición de las tablas exhaustivas validadas por Quint. No se utilizó Quint Connect.

~~~
2026-12-22T22:23:06.3384518Z $ quint typecheck generated/bridge.qnt
2026-12-22T22:23:06.8185562Z $ quint verify --backend tlc generated/bridge.qnt --invariant inv
2026-12-22T22:23:15.1991410Z 638 states generated, 91 distinct states found, 0 states left on queue.
2026-12-22T22:23:15.2229600Z [ok] No violation found (1239ms).
2026-12-22T22:23:25.8213464Z ISOLATED share 41 combinations PASS
2026-12-22T22:23:29.2081323Z ISOLATED accum 147 combinations PASS
2026-12-22T22:23:30.9334919Z SCENARIO [5, True, 3, True, 2]
2026-12-22T22:23:30.9335262Z SCENARIO [5, True, 6, True, 4]
2026-12-22T22:23:30.9335736Z SCENARIO [4, True, 8, False, 4]
2026-12-22T22:23:30.9336066Z SCENARIO [6, False, 8, False, 4]
2026-12-22T22:23:30.9336366Z SCENARIO [3, True, 10, True, 5]
2026-12-22T22:23:30.9336668Z SCENARIO [1, False, 10, True, 5]
2026-12-22T22:23:31.0029611Z RUST REPLAY 100 executions 2000 steps PASS
2026-12-22T22:23:31.0029947Z RESULT R1 PASA 24.67s
~~~

### R2 — Localización independiente del orden

Los 18 casos se ejecutaron individualmente. Los demás nodos aprobaron sus comprobaciones aisladas. Las aserciones de Quint devolvieron QNT508; se registraron los contraejemplos concretos, no errores de sintaxis.

~~~
2026-12-22T22:23:34.3985310Z MUTANT reverse ('s', 'first', 'second') share: Quint contract failure; input={'n': 1} params={} state={} result={'a': 0, 'b': 1}
2026-12-22T22:23:41.2259949Z MUTANT reverse ('s', 'second', 'first') share: Quint contract failure; input={'n': 1} params={} state={} result={'a': 0, 'b': 1}
2026-12-22T22:23:48.1701505Z MUTANT reverse ('first', 's', 'second') share: Quint contract failure; input={'n': 1} params={} state={} result={'a': 0, 'b': 1}
2026-12-22T22:23:55.1697137Z MUTANT reverse ('first', 'second', 's') share: Quint contract failure; input={'n': 1} params={} state={} result={'a': 0, 'b': 1}
2026-12-22T22:24:02.2666254Z MUTANT reverse ('second', 's', 'first') share: Quint contract failure; input={'n': 1} params={} state={} result={'a': 0, 'b': 1}
2026-12-22T22:24:09.3917366Z MUTANT reverse ('second', 'first', 's') share: Quint contract failure; input={'n': 1} params={} state={} result={'a': 0, 'b': 1}
2026-12-22T22:24:16.3280661Z MUTANT unbalanced ('s', 'first', 'second') share: Quint contract failure; input={'n': 2} params={} state={} result={'a': 2, 'b': 0}
2026-12-22T22:24:23.3090803Z MUTANT unbalanced ('s', 'second', 'first') share: Quint contract failure; input={'n': 2} params={} state={} result={'a': 2, 'b': 0}
2026-12-22T22:24:30.2400329Z MUTANT unbalanced ('first', 's', 'second') share: Quint contract failure; input={'n': 2} params={} state={} result={'a': 2, 'b': 0}
2026-12-22T22:24:37.1794409Z MUTANT unbalanced ('first', 'second', 's') share: Quint contract failure; input={'n': 2} params={} state={} result={'a': 2, 'b': 0}
2026-12-22T22:24:44.1753521Z MUTANT unbalanced ('second', 's', 'first') share: Quint contract failure; input={'n': 2} params={} state={} result={'a': 2, 'b': 0}
2026-12-22T22:24:51.2985712Z MUTANT unbalanced ('second', 'first', 's') share: Quint contract failure; input={'n': 2} params={} state={} result={'a': 2, 'b': 0}
2026-12-22T22:25:04.3391325Z MUTANT strict ('s', 'first', 'second') accum: Quint contract failure; input={'v': 0} params={'limit': 3} state={'total': 3} result={'accepted': False, 'out': 3, 'total_next': 3}
2026-12-22T22:25:13.7152875Z MUTANT strict ('s', 'second', 'first') accum: Quint contract failure; input={'v': 0} params={'limit': 3} state={'total': 3} result={'accepted': False, 'out': 3, 'total_next': 3}
2026-12-22T22:25:23.1801817Z MUTANT strict ('first', 's', 'second') accum: Quint contract failure; input={'v': 0} params={'limit': 3} state={'total': 3} result={'accepted': False, 'out': 3, 'total_next': 3}
2026-12-22T22:25:32.7238603Z MUTANT strict ('first', 'second', 's') accum: Quint contract failure; input={'v': 0} params={'limit': 3} state={'total': 3} result={'accepted': False, 'out': 3, 'total_next': 3}
2026-12-22T22:25:42.2053744Z MUTANT strict ('second', 's', 'first') accum: Quint contract failure; input={'v': 0} params={'limit': 3} state={'total': 3} result={'accepted': False, 'out': 3, 'total_next': 3}
2026-12-22T22:25:51.8275984Z MUTANT strict ('second', 'first', 's') accum: Quint contract failure; input={'v': 0} params={'limit': 3} state={'total': 3} result={'accepted': False, 'out': 3, 'total_next': 3}
2026-12-22T22:25:51.8279816Z BLAME 18 /18
2026-12-22T22:25:51.8280280Z RESULT R2 PASA 140.82s
~~~

### R3, R4, R6, R7 — Evidencia

~~~
2026-12-22T22:25:51.8280507Z GRAPH REJECTED first: unconnected input v
2026-12-22T22:25:51.8280986Z GRAPH REJECTED first: inputs from different root ports ['n', 'other']
2026-12-22T22:25:51.8285883Z GRAPH REJECTED first: cycle
2026-12-22T22:25:51.8286190Z RESULT R3 PASA 0.00s
2026-12-22T22:25:53.3919528Z PURITY REJECTED file share: isolated no_std/forbid(unsafe_code) compilation rejected; input=source state=source
2026-12-22T22:25:53.3922937Z PURITY REJECTED include share: purity forbidden syntax include_str; input=source state=source
2026-12-22T22:25:53.5026284Z PURITY REJECTED unsafe share: isolated no_std/forbid(unsafe_code) compilation rejected; input=source state=source
2026-12-22T22:25:53.5031607Z PURITY REJECTED extern share: purity forbidden syntax extern; input=source state=source
2026-12-22T22:25:53.5032048Z PURITY REJECTED env share: purity forbidden syntax env; input=source state=source
2026-12-22T22:25:53.5032333Z RESULT R4 PASA 1.67s
2026-12-22T22:25:53.5036493Z BYTE IDENTICAL ['bridge.qnt', 'main.rs', 'map.json']
2026-12-22T22:25:53.5036863Z RESULT R6 PASA 0.00s
2026-12-22T22:25:54.2348611Z WEAK CONDITIONS ACCEPT UNBALANCED OUTPUT
2026-12-22T22:25:54.2348988Z RESULT R7 PASA 0.73s
~~~

El nodo válido de R4 con let, match y función auxiliar pasó las 41 combinaciones. El acceso a archivos y unsafe se rechazaron por compilación en crate aislado; las otras tres variantes por sintaxis prohibida. R7 pasó intencionalmente: sin la condición de equilibrio, un reparto no deseado satisface las condiciones restantes. Un resultado verde depende de la fuerza de la especificación.

### R5 — Pull requests reales

| PR | Resultado exigido | Resultado observado | Actions |
|---|---|---|---|
| [#1](https://github.com/bugtracker-site/legendary-happiness/pull/1) | Verde, un nodo | SUCCESS | [Run 51184630126](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51184630126) |
| [#2](https://github.com/bugtracker-site/legendary-happiness/pull/2) | Rojo por alcance | FAILURE | [Run 51184636061](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51184636061) |
| [#3](https://github.com/bugtracker-site/legendary-happiness/pull/3) | Rojo por alcance | FAILURE | [Run 51184646128](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51184646128) |

Los tres PR apuntan a ronda-2 y no se fusionaron. Se verificaron con el commit base `db403e1129daaebf667745c41bc95d27530c1888`. El cambio posterior corrigió exclusivamente el tipo de retorno en generate.py, no la compuerta ni las propuestas.

~~~
PR #1
2026-12-22T22:18:50.0497675Z HEAD is now at db403e1 Ronda 2: contratos Quint, validación aislada y compuerta desde base
2026-12-22T22:18:58.7935661Z ISOLATED share 41 combinations PASS
2026-12-22T22:18:58.7936795Z PROPOSAL PASS share

PR #2
2026-12-22T22:19:10.4588794Z HEAD is now at db403e1 Ronda 2: contratos Quint, validación aislada y compuerta desde base
2026-12-22T22:19:25.5528057Z SCOPE REJECTED: ['graph.json', 'nodes/share.rs']; exactly one node .rs required

PR #3
2026-12-22T22:18:56.1964014Z HEAD is now at db403e1 Ronda 2: contratos Quint, validación aislada y compuerta desde base
2026-12-22T22:19:00.5978926Z SCOPE REJECTED: ['tools/check.py']; exactly one node .rs required
~~~

## 2. Intentos fallidos y correcciones

- La primera ejecución falló R1: Quint exige tipo de retorno explícito si los argumentos de choices están anotados. Se corrigió el generador para producir Set de tuplas tipadas. No se alteraron condiciones, escenario ni pruebas. R2, R3, R4, R6 y R7 pasaron ya en la primera ejecución. Log: 22:18:07.1843913Z Error QNT000, mismatched input '=' expecting ':'; 22:18:07.1968026Z RESULT R1 FALLA. La segunda ejecución completa pasó.
- Las ramas auxiliares con prefijo ronda-2/ devolvieron HTTP 422 por colisión con la referencia ronda-2; se crearon con guiones.
- La fórmula Rust de share se obtuvo en **un intento de implementación** (b = n / 2; a = n - b). La primera ejecución falló antes de verificar esa implementación en R1, por el error de sintaxis del generador. No se modificó el nodo original para corregirlo. Las variantes de R2, R4, R5 y R7 son pruebas deliberadas, no intentos de corregir el original.

## 3. Decisiones y desviaciones

- Se eligió un esquema JSON plano de grafo, con dominios explícitos y referencias de puerto. El límite de las salidas/estado de accum depende de su parámetro; los valores de salida se eligen de tuplas de dominios filtradas mediante las condiciones Quint copiadas, no mediante una traducción de las fórmulas. La condición de total_next usa paréntesis alrededor de if como agrupación sintáctica; no cambia su significado.
- Se ordenan instancias topológicamente, de modo que el orden de entrada del JSON no determina el culpable. Los dominios de entradas aisladas y los dominios raíz son distintos tal como pide el documento.
- Se usó una semilla fija 2026 para las 100 secuencias Rust, con reinicio de estado en cada proceso. Se validan contra las tablas de resultados exhaustivos comprobadas por Quint y se verifica el invariante del sistema en las secuencias.
- No se añadieron dependencias Python ni Rust, servicios, interfaces o despliegues. generated/ se regenera y se conserva como artefacto. No se utilizó Quint Connect. No se tocó main.

## 4. Trabajo adicional

Se conservó el fallo inicial en este informe y se volvió a ejecutar la suite completa tras corregirlo. Se comprobaron los nombres y límites específicos ausentes en los dos scripts y la referencia main intacta. No se fusionó ningún PR.

## 5. Limitaciones conocidas

- La gramática de grafo soporta el subconjunto acíclico, de puertos y tipos finitos de esta prueba; no afirma manejar grafos generales. Los datos del experimento no representan un dominio de producto.
- La verificación TLC prueba el modelo finito de condiciones; la comprobación aislada cubre todos los casos declarados y las 100 ejecuciones cubren 2000 pasos concretos, no todos los programas Rust ni otros dominios.
- no_std y forbid(unsafe_code) con la prohibición léxica explícita comprueban las restricciones pedidas, pero el analizador léxico es conservador y no un parser completo de Rust ni un sandbox para código arbitrariamente hostil. El ejecutable de integración utiliza módulos Rust con std en el envoltorio, después de verificar los nodos aislados. Un programa puede consumir tiempo o memoria; la prueba limita el tiempo de ejecución.
- La compuerta obtiene los archivos por git diff y se ejecuta desde la base real comprobada en los tres PR. El workflow de pull_request se carga desde la propuesta de merge: no se configuró protección administrativa de rama ni un mecanismo externo contra un PR que altere el workflow mismo. La comparación directa de base y cabeza presupone una propuesta basada en ese commit; si la base avanza, una propuesta antigua puede requerir actualización para evitar que cambios ajenos aparezcan en el diff. Los tres checks documentados corresponden al snapshot exacto indicado.
- El diagnóstico de una aserción concreta utiliza bisección de pruebas Quint. Los 18 rechazos observados incluyen QNT508 y un contraejemplo; el tratamiento general de errores de infraestructura no equivale a un clasificador exhaustivo de todos los errores de Quint.

## 6. Versiones observadas

Quint 0.35.0, Java Temurin 21.0.13.1+2, Rust estable 1.100.1 (20ddd0171 2026-11-25), Python 3.14.4. Runner ubuntu-latest. Duración de la ejecución final según primera y última línea del log: aproximadamente 187 s.

