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
