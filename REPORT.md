# REPORT.md — Fase 3: control sin huecos y primera vista

Fecha de ejecución UTC: 2026-12-23 (22 de diciembre en Bolivia). Rama: fase-3, desde ronda-2. main se verificó sin cambios (9111d1cd6b0f5f85bcde422adf0ba366231444f6).

**Pruebas técnicas: PASA. Publicación de GitHub Pages: PASA (intento 3).**

## 1. Resultados y evidencia

- [Ejecución final](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401), commit a468af7c19ab6b09ef44d7f0a82548e3fa66a08c: job experiment SUCCESS; job pages FAILURE.
- [Primera ejecución](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204048585): experiment SUCCESS, Pages FAILURE.
- [Log de experiment](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418).
- [Artefacto con las dos páginas HTML](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/artifacts/17609338119).
- [Artefacto de Pages](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/artifacts/17608649586).
- [Modelo, código y evidencia generados](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/artifacts/17608109005).

| Prueba | Estado | Evidencia UTC |
|---|---|---|
| R1 | PASA | [00:06:25.5579770 RESULT R1 PASA 11.77s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| R2 | PASA | [00:07:59.0278379 RESULT R2 PASA 93.47s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| R3 | PASA | [00:07:59.0285140 RESULT R3 PASA 0.00s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| R4 | PASA | [00:07:59.6728499 RESULT R4 PASA 0.64s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| R6 | PASA | [00:07:59.6828208 RESULT R6 PASA 0.01s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| R7 | PASA | [00:08:00.3361561 RESULT R7 PASA 0.65s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| F3-AST | PASA | [00:08:01.0903533 RESULT F3-AST PASA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| F3-RANGE | PASA | [00:08:03.3342517 RESULT F3-RANGE PASA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| F3-HIERARCHY | PASA | [00:08:10.4303265 RESULT F3-HIERARCHY PASA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| F3-ITF | PASA | [00:08:20.3761098 RESULT F3-ITF PASA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| F3-DEMO | PASA | [00:08:24.5339737 RESULT F3-DEMO PASA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158155393418) |
| R5 | PASA | PR #4 verde; #5 y #6 rojos por alcance (enlaces debajo) |
| F3-PAGE-GENERATION | PASA | 00:08:24.5757700Z PAGE GENERATED index.html; 00:08:24.5760243Z PAGE GENERATED demo.html |
| F3-PAGES-PUBLISH (intento inicial) | BLOQUEADO | [configure-pages: Resource not accessible by integration](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158156989298) |

### Regresión R1–R7

Se conserva tests/run_cases.py byte a byte de ronda-2. Se ejecuta en una copia temporal plana con el grafo anterior, los dominios de conexión explícitos y las herramientas nuevas. No se eliminan los 18 casos ni las aserciones originales. R5 se repite con tres PR reales hacia fase-3, sin fusionarlos.

- [PR #4](https://github.com/bugtracker-site/legendary-happiness/pull/4): SUCCESS. [Actions](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204530020/job/158155567085).
- [PR #5](https://github.com/bugtracker-site/legendary-happiness/pull/5): FAILURE por alcance. [Actions](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204227010/job/158154572711).
- [PR #6](https://github.com/bugtracker-site/legendary-happiness/pull/6): FAILURE por alcance. [Actions](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204230548/job/158154585921).

~~~
PR #4
2026-12-23T00:06:21.1206725Z HEAD is now at 42bad52 Merge 74c549f90f5740cc01555f23aa84cab724010883 into a468af7c19ab6b09ef44d7f0a82548e3fa66a08c
2026-12-23T00:06:21.2646711Z HEAD is now at 3a2d02a Fase 3: AST fail-closed, rangos, compuestos, ITF y vistas estáticas
2026-12-23T00:06:42.0107986Z ISOLATED share 41 combinations PASS
2026-12-23T00:06:42.7386483Z ISOLATED share 7 combinations PASS
2026-12-23T00:06:42.7387496Z PROPOSAL PASS share

PR #5
2026-12-23T00:04:59.6140422Z HEAD is now at 99c9d10 Merge 0e7fa5e58a6d67d5b90393a2f85f330ccbe008ef into 3a2d02a53d8c6433cfca3cfbce1db18445a5a539
2026-12-23T00:05:00.1702586Z HEAD is now at 3a2d02a Fase 3: AST fail-closed, rangos, compuestos, ITF y vistas estáticas
2026-12-23T00:05:28.5349491Z SCOPE REJECTED: ['graph.json', 'nodes/share.rs']; exactly one node .rs required

PR #6
2026-12-23T00:04:42.1532925Z HEAD is now at 079a581 Merge 820c965700325c583c521361d39bd0195f3d7f28 into 3a2d02a53d8c6433cfca3cfbce1db18445a5a539
2026-12-23T00:04:42.2681748Z HEAD is now at 3a2d02a Fase 3: AST fail-closed, rangos, compuestos, ITF y vistas estáticas
2026-12-23T00:04:57.1116870Z SCOPE REJECTED: ['tools/check.py']; exactly one node .rs required
~~~

### AST y compilación aislada

Herramienta Rust con syn =2.0.106 y lista de permitidos explícita. El AST se comprueba antes de rustc, de modo que macros de lectura no se expanden antes de rechazarlas. Se conserva la compilación no_std/forbid(unsafe_code), sin dependencias de los nodos. La herramienta AST es una crate separada. El nodo burlador exacto se rechaza sin crear /tmp/burlada. 15 variantes rechazadas (incluida la original); el nodo con let, match y auxiliar pasa.

~~~
2026-12-23T00:08:01.0731211Z AST REJECTED exact bypass share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0744154Z AST REJECTED macro share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0758207Z AST REJECTED attribute share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0770127Z AST REJECTED unsafe share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0781998Z AST REJECTED extern share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0794134Z AST REJECTED use share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0806151Z AST REJECTED const share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0818313Z AST REJECTED static share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0829995Z AST REJECTED mod share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0842337Z AST REJECTED qualified path share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0853878Z AST REJECTED method call share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0865729Z AST REJECTED closure share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0878107Z AST REJECTED loop share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0889816Z AST REJECTED include share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0901697Z AST REJECTED env share: isolated compilation rejected by AST preflight; purity forbidden syntax; input=source state=source
2026-12-23T00:08:01.0903251Z AST REJECTIONS 15
2026-12-23T00:08:01.0903533Z RESULT F3-AST PASA
~~~

### Rangos y parámetros reales

La salida aislada de share conserva 0..40, pero sus rangos de conexión de instancia se declaran 0..6 porque recibe n de 0..6. No se recortan las elecciones del modelo Quint para hacer pasar esta prueba: la variable range_ok incluye las comprobaciones y forma parte del invariante. Cada instancia se verifica con su parámetro real y los rangos de los orígenes. Los chequeos Rust se realizan antes y después de cada llamada e incluyen estado y parámetros. El caso negativo modifica únicamente una copia del grafo.

~~~
2026-12-23T00:08:01.0909424Z RANGE REJECTED s.a -> first__layer__cell.v: incompatible range [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10] not contained in [0, 1, 2, 3, 4, 5, 6]
2026-12-23T00:08:01.3522044Z RUNTIME RANGE REJECTED thread 'main' (5413) panicked at /tmp/tmp4ejccluw/generated/main.rs:36:5:
2026-12-23T00:08:01.3522523Z range violation root/s.a: 7
2026-12-23T00:08:01.9118591Z INSTANCE root/s PASS 7
2026-12-23T00:08:02.6604738Z INSTANCE root/first/layer/cell PASS 77
2026-12-23T00:08:03.3342121Z INSTANCE root/second/layer/cell PASS 42
2026-12-23T00:08:03.3342517Z RESULT F3-RANGE PASA
~~~

### Jerarquía y trazas directas

El compuesto outer contiene inner, que contiene un accum. Ambos usos de outer tienen estados separados y parámetros 10 y 5. Se conserva el escenario de ronda-2. TLC explora 358 estados distintos en el nuevo modelo y no encuentra violaciones. Se comparan directamente todas las variables de las trazas ITF, incluidas entradas registradas, estados y salidas, con las filas emitidas por el ejecutable Rust. No se reimplementa la transición en Python para esa prueba.

~~~
2026-12-23T00:06:23.6547613Z 638 states generated, 91 distinct states found, 0 states left on queue.
2026-12-23T00:08:10.2190484Z 2507 states generated, 358 distinct states found, 0 states left on queue.
2026-12-23T00:08:10.4301872Z HIERARCHY PATHS {'s': 'root/s', 'first__layer__cell': 'root/first/layer/cell', 'second__layer__cell': 'root/second/layer/cell'} INDEPENDENT STATES {'s': {}, 'first__layer__cell': {'total': 'first__layer__cell__total'}, 'second__layer__cell': {'total': 'second__layer__cell__total'}}
2026-12-23T00:08:10.4303265Z RESULT F3-HIERARCHY PASA
2026-12-23T00:08:20.3737119Z DIRECT ITF 100 traces 2000 steps
2026-12-23T00:08:20.3761098Z RESULT F3-ITF PASA
~~~

### Páginas generadas a partir de evidencia

index.html y demo.html son HTML estático móvil sin servidor ni editor. Los compuestos se abren mediante details; hojas muestran entradas, salidas, parámetros, estado, condiciones, código, conexiones y evidencia. La demostración ejecuta el mutante de reparto antes de marcarlo en rojo, y conserva su contraejemplo. No se inventan estados: falta de evidencia significa sin comprobar.

~~~
2026-12-23T00:08:23.1231561Z DEMO REJECTED root/s share: Quint contract failure; input={'n': 2} params={} state={} result={'a': 2, 'b': 0}
2026-12-23T00:08:24.5339737Z RESULT F3-DEMO PASA
2026-12-23T00:08:24.5757700Z PAGE GENERATED index.html 7160
2026-12-23T00:08:24.5760243Z PAGE GENERATED demo.html 7353
~~~

Pages no se pudo habilitar desde el token de Actions, aunque el job solicita pages:write/id-token:write.

~~~
2026-12-23T00:08:42.2171945Z ##[warning]Get Pages site failed. Error: Not Found - https://docs.github.com/rest/pages/pages#get-a-apiname-pages-site
2026-12-23T00:08:42.4057646Z ##[error]Create Pages site failed. Error: Resource not accessible by integration - https://docs.github.com/rest/pages/pages#create-a-apiname-pages-site
2026-12-23T00:08:42.4069656Z ##[error]HttpError: Resource not accessible by integration - https://docs.github.com/rest/pages/pages#create-a-apiname-pages-site
~~~

Para habilitar: Settings → Pages → Build and deployment → Source → GitHub Actions, y después reejecutar el job fallido de Pages. URL prevista (todavía no publicada ni verificada): https://bugtracker-site.github.io/legendary-happiness/ y demo.html.

## 2. Intentos fallidos y decisiones

- Primera ejecución de la PR válida: Quint intentó obtener su evaluador nativo y la API devolvió límite de peticiones (QNT516); se fijó el backend TypeScript de Quint para los tests de contratos, sin cambiar condiciones, entradas ni aserciones y manteniendo TLC para verificación. La PR se reejecutó y pasó. Se registra el fallo original en [run 51204220751](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204220751). 
- Se usa git diff de merge-base a cabeza para que los cambios posteriores de la base no se atribuyan a la propuesta. El script se ejecuta desde la base; no se fusionan PR.
- Primera y segunda publicación de Pages: no existe configuración de Pages y la creación automática fue rechazada por permisos de la integración. No se cambió main, no se usaron servicios alternativos ni credenciales adicionales.
- Se eligió una estructura de compuestos mediante definiciones y alias de puertos/estado; el generador aplana internamente y conserva rutas de jerarquía. El grafo plano anterior se mantiene como fixture de regresión con rangos de conexión explícitos, sin cambiar sus condiciones.
- El mensaje de rechazo previo de R4 mantiene la cadena de diagnóstico esperada, aclarando que la compilación se rechaza en el preflight AST, no que rustc haya procesado el nodo prohibido.

## 3. Limitaciones

- El allowlist es deliberadamente estricto: solo el subconjunto de Rust enumerado, tipos i64/bool/tuplas, literales enteros y booleanos; puede rechazar Rust puro que quede fuera de ese subconjunto. No es una garantía de aislamiento ante fallos del compilador o denegación de servicio por recursión; existen límites de tiempo.
- Los dominios finitos y la jerarquía son los de la prueba. Los alias se aplanan para ejecutar y verificar; no es un editor ni un motor general. Se permiten refinamientos explícitos de rango por instancia, respaldados por verificación de rango en el modelo jerárquico y por comprobaciones concretas de los nodos.
- R5 verifica el script de la base para los tres casos exigidos. No configura protección de rama ni un control externo contra cambios maliciosos del propio workflow; el evento pull_request puede cargar la versión del workflow de la propuesta, como ya se documentó en ronda-2.
- La vista es una representación de nodos y conexiones por tarjetas y enlaces de puerto, no un editor gráfico; no se probó físicamente en un Android. El HTML y su evidencia están generados y conservados, pero la URL de Pages no está activa hasta habilitar el servicio.
- TLC verifica el modelo finito, y la comparación ITF verifica 2000 pasos concretos; no constituye una prueba universal de equivalencia Rust/Quint fuera de los dominios declarados.


## 4. Reintento de publicación tras activar GitHub Actions como fuente

El usuario confirmó la selección de GitHub Actions en Settings → Pages. Se reejecutó únicamente el trabajo fallido de publicación del [run 51204476401, intento 2](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/attempts/2). El job experiment conserva SUCCESS; el [job pages](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158160794977) concluyó FAILURE antes de ejecutar pasos (0 steps; 00:14:54–00:14:56 UTC). El log no existe y no hay aprobaciones de despliegue pendientes según la API. No se pudo confirmar la causa exacta ni la configuración administrativa del entorno con la integración disponible. La restricción de ramas del entorno github-pages es la hipótesis principal; verificar en Settings → Environments → github-pages → Deployment branches and tags que fase-3 está autorizada. La publicación sigue BLOQUEADA; no se modificó main ni se eludieron protecciones.

## 5. Publicación exitosa tras autorizar fase-3

El usuario confirmó la autorización de fase-3 en el entorno github-pages. Se reejecutó únicamente el trabajo fallido, sin repetir las pruebas. [Intento 3: SUCCESS](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/attempts/3), [log de Pages](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204476401/job/158163451907).

- 2026-12-23T00:19:32.3217115Z Created deployment for a468af7c19ab6b09ef44d7f0a82548e3fa66a08c.
- 2026-12-23T00:19:37.5204383Z Reported success!
- 2026-12-23T00:19:37.5428955Z Evaluated environment url: https://bugtracker-site.github.io/legendary-happiness/

F3-PAGES-PUBLISH: PASA. URLs: [correcta](https://bugtracker-site.github.io/legendary-happiness/) y [demostración](https://bugtracker-site.github.io/legendary-happiness/demo.html). La publicación está confirmada por Actions; no se realizó prueba física en un teléfono. El bloqueo administrativo anterior queda resuelto. No se modificó main.


# Fase 4 — grafo móvil

**PASA: navegador táctil, regresión y publicación.** [Ejecución final SUCCESS](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235), commit de código `e6a72b025b6d46fde9a195ccc62e7d16c211846f`. [Página correcta](https://bugtracker-site.github.io/legendary-happiness/) · [Demostración](https://bugtracker-site.github.io/legendary-happiness/demo.html). main conserva `9111d1cd6b0f5f85bcde422adf0ba366231444f6`.

## Resultados

| Prueba | Resultado | Evidencia |
|---|---|---|
| R1 | PASA | [00:37:57.8109266 RESULT R1 PASA 10.89s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| R2 | PASA | [00:39:16.5285905 RESULT R2 PASA 78.72s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| R3 | PASA | [00:39:16.5295856 RESULT R3 PASA 0.00s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| R4 | PASA | [00:39:17.0856308 RESULT R4 PASA 0.56s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| R6 | PASA | [00:39:17.0877372 RESULT R6 PASA 0.00s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| R7 | PASA | [00:39:17.6326940 RESULT R7 PASA 0.54s](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| F3-AST | PASA | [00:39:18.3133551 RESULT F3-AST PASA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| F3-RANGE | PASA | [00:39:20.2703455 RESULT F3-RANGE PASA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| F3-HIERARCHY | PASA | [00:39:25.9197404 RESULT F3-HIERARCHY PASA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| F3-ITF | PASA | [00:39:34.6311971 RESULT F3-ITF PASA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| F3-DEMO | PASA | [00:39:38.2120564 RESULT F3-DEMO PASA](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| F4-BROWSER | PASA | [00:40:13.6824945 RESULT F4-BROWSER PASA 390x844 touch, 2 published views + 13 leaf fixture, 3 composite levels, failure propagation, exact counts, no overlapping boxes](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158174092783) |
| R5 | PASA en la fase anterior; no reejecutada en fase 4 | [PR válida](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204530020), [grafo fuera de alcance](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204227010), [compuerta fuera de alcance](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51204230548); gate y job proposal sin cambios |
| Capturas en fase-3 | PASA | [Job screenshots](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158175843695), [commit 5e11f26](https://github.com/bugtracker-site/legendary-happiness/commit/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea) |
| Pages | PASA | [Job pages](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/job/158175985805) |

## Evidencia de interacción y disposición

Chromium con Playwright 1.51.1, Ubuntu 24.04, viewport 390×844, isMobile y hasTouch. Se recorrieron todos los niveles de ambas páginas y del grafo adicional (13 hojas instanciadas, tres niveles de compuestos y reparto a seis hojas en cada compuesto profundo). Se cotejaron las cajas, las conexiones puerto a puerto, la dirección de las flechas y la ausencia de superposición de cajas contra graph.json y tests/layout_graph.json. Se probaron el botón Volver y el historial del navegador, el panel inferior, el plegado de fuentes y las etiquetas de estado. Se probó pellizco real mediante eventos táctiles CDP y desplazamiento nativo de un dedo. El grafo adicional tiene un fallo real de Quint en una hoja profunda: los tres compuestos que lo contienen aparecen con fallo y las hojas sin evidencia se muestran sin comprobar. No se publica ese grafo de prueba, solo las dos vistas solicitadas.

~~~
2026-12-23T00:39:39.1961340Z CONDITION WITNESS root/s {"input": {"n": 2}, "params": {}, "state": {}, "result": {"a": 2, "b": 0}, "violated": ["a - b <= 1"]}
2026-12-23T00:39:43.3664573Z CONDITION WITNESS root/west/middle/deep/leaf_01 {"input": {"n": 2}, "params": {}, "state": {}, "result": {"a": 2, "b": 0}, "violated": ["a - b <= 1"]}
2026-12-23T00:40:09.0245428Z LEVEL root boxes 8 edges 7 no overlap
2026-12-23T00:40:09.7519263Z TOUCH pinch 220 percent and native swipe PASS
2026-12-23T00:40:09.8297911Z LEVEL root boxes 8 edges 7 no overlap
2026-12-23T00:40:10.0888203Z LEVEL root/first boxes 4 edges 3 no overlap
2026-12-23T00:40:10.1353257Z LEVEL root/first/layer boxes 4 edges 3 no overlap
2026-12-23T00:40:10.2652958Z LEVEL root/first boxes 4 edges 3 no overlap
2026-12-23T00:40:10.3980763Z LEVEL root boxes 8 edges 7 no overlap
2026-12-23T00:40:10.4547898Z LEVEL root/second boxes 4 edges 3 no overlap
2026-12-23T00:40:10.5021290Z LEVEL root/second/layer boxes 4 edges 3 no overlap
2026-12-23T00:40:10.6316187Z LEVEL root/second boxes 4 edges 3 no overlap
2026-12-23T00:40:10.7658364Z LEVEL root boxes 8 edges 7 no overlap
2026-12-23T00:40:10.8197208Z LEVEL root/first boxes 4 edges 3 no overlap
2026-12-23T00:40:10.8840301Z LEVEL root/first/layer boxes 4 edges 3 no overlap
2026-12-23T00:40:11.1206489Z LEVEL root/first boxes 4 edges 3 no overlap
2026-12-23T00:40:11.2484862Z LEVEL root boxes 8 edges 7 no overlap
2026-12-23T00:40:11.2485326Z HISTORY Android-style back and button PASS
2026-12-23T00:40:11.2717708Z LEVEL root boxes 8 edges 7 no overlap
2026-12-23T00:40:11.3239009Z LEVEL root/first boxes 4 edges 3 no overlap
2026-12-23T00:40:11.3677729Z LEVEL root/first/layer boxes 4 edges 3 no overlap
2026-12-23T00:40:11.4989504Z LEVEL root/first boxes 4 edges 3 no overlap
2026-12-23T00:40:11.6316290Z LEVEL root boxes 8 edges 7 no overlap
2026-12-23T00:40:11.6853212Z LEVEL root/second boxes 4 edges 3 no overlap
2026-12-23T00:40:11.7348419Z LEVEL root/second/layer boxes 4 edges 3 no overlap
2026-12-23T00:40:11.8634215Z LEVEL root/second boxes 4 edges 3 no overlap
2026-12-23T00:40:12.0007027Z LEVEL root boxes 8 edges 7 no overlap
2026-12-23T00:40:12.2222410Z LEVEL root boxes 7 edges 6 no overlap
2026-12-23T00:40:12.2732230Z LEVEL root/west boxes 4 edges 3 no overlap
2026-12-23T00:40:12.3172533Z LEVEL root/west/middle boxes 4 edges 3 no overlap
2026-12-23T00:40:12.3690899Z LEVEL root/west/middle/deep boxes 9 edges 8 no overlap
2026-12-23T00:40:12.4974939Z LEVEL root/west/middle boxes 4 edges 3 no overlap
2026-12-23T00:40:12.6315670Z LEVEL root/west boxes 4 edges 3 no overlap
2026-12-23T00:40:12.7652407Z LEVEL root boxes 7 edges 6 no overlap
2026-12-23T00:40:12.8175692Z LEVEL root/east boxes 4 edges 3 no overlap
2026-12-23T00:40:12.8676866Z LEVEL root/east/middle boxes 4 edges 3 no overlap
2026-12-23T00:40:12.9187348Z LEVEL root/east/middle/deep boxes 9 edges 8 no overlap
2026-12-23T00:40:13.0479128Z LEVEL root/east/middle boxes 4 edges 3 no overlap
2026-12-23T00:40:13.1800777Z LEVEL root/east boxes 4 edges 3 no overlap
2026-12-23T00:40:13.3146671Z LEVEL root boxes 7 edges 6 no overlap
~~~

## Capturas

[Directorio evidence/screens](https://github.com/bugtracker-site/legendary-happiness/tree/fase-3/evidence/screens) y [artefacto de navegador](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51210028235/artifacts/17612455343). Las diez capturas son PNG de 390×844 producidas en Actions, no imágenes reconstruidas manualmente.

- [01-correct-root.png](https://github.com/bugtracker-site/legendary-happiness/blob/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea/evidence/screens/01-correct-root.png)
- [02-correct-panned.png](https://github.com/bugtracker-site/legendary-happiness/blob/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea/evidence/screens/02-correct-panned.png)
- [03-compound.png](https://github.com/bugtracker-site/legendary-happiness/blob/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea/evidence/screens/03-compound.png)
- [04-inner.png](https://github.com/bugtracker-site/legendary-happiness/blob/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea/evidence/screens/04-inner.png)
- [05-node-panel.png](https://github.com/bugtracker-site/legendary-happiness/blob/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea/evidence/screens/05-node-panel.png)
- [06-demo-root.png](https://github.com/bugtracker-site/legendary-happiness/blob/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea/evidence/screens/06-demo-root.png)
- [07-demo-counterexample.png](https://github.com/bugtracker-site/legendary-happiness/blob/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea/evidence/screens/07-demo-counterexample.png)
- [08-fixture-root.png](https://github.com/bugtracker-site/legendary-happiness/blob/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea/evidence/screens/08-fixture-root.png)
- [09-fixture-fanout.png](https://github.com/bugtracker-site/legendary-happiness/blob/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea/evidence/screens/09-fixture-fanout.png)
- [10-fixture-failure.png](https://github.com/bugtracker-site/legendary-happiness/blob/5e11f268d56ca1f1be7553ba5f4bb9d3cce650ea/evidence/screens/10-fixture-failure.png)

## Publicación

~~~
2026-12-23T00:40:46.6060330Z Created deployment for e6a72b025b6d46fde9a195ccc62e7d16c211846f, ID: e6a72b025b6d46fde9a195ccc62e7d16c211846f
2026-12-23T00:40:51.7549615Z Reported success!
2026-12-23T00:40:51.7785594Z Evaluated environment url: https://bugtracker-site.github.io/legendary-happiness/
~~~

## Decisiones, desviaciones e intentos fallidos

- Se eligió un algoritmo propio de capas topológicas en JavaScript y SVG, con alturas determinadas por el número de puertos; no se incorporó biblioteca externa de disposición. Las cajas y flechas se construyen del JSON en cada nivel, sin coordenadas ni nombres de instancias hardcodeados en el visor. El panel describe entradas, salidas, estado y condiciones y pliega JSON, Quint y Rust. Los contraejemplos se desglosan de la evidencia de la compuerta y cada condición se comprueba individualmente con Quint, sin deducir el fallo a partir de una fórmula escrita a mano.
- El primer intento [51209416313](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51209416313) pasó R1–R4, R6–R7 y fase 3, pero falló la instalación de Chromium con Playwright 1.51.1: Ubuntu 26.04 no compatible (00:36:59.2367184Z). Se fijó ubuntu-24.04 para el job experiment, sin modificar pruebas ni condiciones, y se reejecutó la suite completa. Se fijó Playwright solo como dependencia de pruebas, no del sitio.
- Se agregaron tools/graph_view.html, tests/layout_graph.json y tests/browser_graph.cjs, y se reemplazó tools/site.py. Se comprobó igualdad de SHA de tools/check.py, tools/generate.py, tests/run_cases.py, tests/phase3.py, tests/regression.py y graph.json con la versión de fase 3. No se cambiaron nodos, condiciones ni escenario. La regresión R5 conserva los tres PR y resultados de fase 3; no se abrieron nuevas PR porque el gate y el job proposal no cambiaron.
- El job screenshots escribe solo evidence/screens en fase-3 usando el token de Actions con contents:write y evita bucles de CI mediante paths-ignore. No se modificó main.

## Limitaciones

- El historial del navegador y los gestos se verificaron en Chromium con emulación móvil; no en un Android físico. El tamaño inicial prioriza texto legible y por ello los grafos anchos requieren desplazamiento; se puede ampliar y reducir. La prueba de no superposición se refiere a cajas, no garantiza ausencia de cruces entre flechas para cualquier DAG. El subconjunto de grafo es el mismo esquema acíclico existente. La página es solo lectura y no contiene servicios, edición ni IA. La evidencia de aprobación sigue acotada a los dominios y pruebas ya documentados.
