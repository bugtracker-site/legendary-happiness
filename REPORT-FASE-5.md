# Fase 5 — prueba de integración con mundo exterior

**Veredicto: REPLANTEAR.** Se ejecutó el experimento, pero el diseño no satisface la seguridad física de envío tras una interrupción. No se declara aprobada la fase. Rama fase-3; main intacta (9111d1cd6b0f5f85bcde422adf0ba366231444f6).

## Resultados

[Ejecución decisiva de GitHub Actions](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51217025424) · [log](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51217025424/job/158197438428) · [artefacto con trazas y semillas](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51217025424/artifacts/17612854042). Código probado: 076508d422c6e74d24797a0b0f98d55a05dbe2aa.

| Prueba | Resultado | Evidencia |
|---|---|---|
| D1 | FALLA | TLC: invariante violado, 416 estados generados, 49 distintos, 36 pendientes; búsqueda detenida al hallar contraejemplo. |
| D2 | PASA | 5.000 casos por nodo, 20.000 en total. Muestreo de transiciones alcanzables, con repeticiones; no prueba exhaustiva. |
| D3 | PASA | 500 trazas, 8.000 pasos; estado candidato, persistido y órdenes. |
| D4 | FALLA | 1.000 semillas ejecutadas, 882 sin fallo observado y 118 con fallo. |
| D5 | PASA | 8/8 mutaciones detectadas y atribuidas a su nodo, usando oráculo Quint. |
| D6 | PASA | 2/2 mutaciones reales del adaptador: pérdida de persistencia y alteración del identificador. |
| D7 | FALLA global | Se comprobó backoff creciente y seis envíos con estado desconocido final; sigue violándose el invariante de seguridad. No equivale a una variante certificada. |
| Compuerta ampliada | PASA en casos ejecutados | Los cuatro nodos válidos aceptados y ocho construcciones abusivas rechazadas. |
| Regresión previa | PASA | [Ejecución posterior a ampliación y corrección del modelo](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51216451308). La regresión de fase 4 pasó sin alterar sus pruebas; R5 conserva sus PR históricos, no fue reejecutada. |

Cada job tiene límite de 20 minutos. La ejecución decisiva final tardó aproximadamente un minuto desde que comenzó D1-D7; no agotó el límite.

## Fallo decisivo reproducible

Semilla 7: la biblioteca entrega Disconnected y ya está físicamente desconectada. El proceso se interrumpe antes de guardar la transición; al reiniciar el checkpoint todavía dice online=true. Luego llega Item(seq=1,value=1); la transición pura genera Send y se intenta el envío aunque el servicio está desconectado. La biblioteca no aplica el envío, pero se incumple «desconectado no se envía nada». TLC detecta el mismo tipo de divergencia al representar por separado la conectividad física. No se introdujo una decisión de filtrado en el adaptador ni se debilitó la condición para ocultarlo. El contrato de entrega fiable de eventos o una forma de reestablecer conocimiento de conexión al reiniciar no está demostrado. Las 118 semillas están guardadas en evidence/d4-failed-seeds.txt dentro del artefacto.

~~~
Error: Invariant q_inv is violated.
416 states generated, 49 distinct states found, 36 states left on queue.
SEED7 step 0 event Disconnected physical false before State { next: 1, active: 0, value: 0, tries: 0, wait: 0, online: true, one: Empty, two: Empty, full: false } candidate State { next: 1, active: 0, value: 0, tries: 0, wait: 0, online: false, one: Empty, two: Empty, full: false } orders [Order { kind: Reconnect, id: 0, value: 0 }, Order { kind: None, id: 0, value: 0 }, Order { kind: None, id: 0, value: 0 }, Order { kind: None, id: 0, value: 0 }] crash 0
SEED7 step 1 event Item { seq: 1, value: 1 } physical false before State { next: 1, active: 0, value: 0, tries: 0, wait: 0, online: true, one: Empty, two: Empty, full: false } candidate State { next: 2, active: 1, value: 1, tries: 1, wait: 1, online: true, one: Pending, two: Empty, full: false } orders [Order { kind: None, id: 0, value: 0 }, Order { kind: None, id: 0, value: 0 }, Order { kind: None, id: 0, value: 0 }, Order { kind: Send, id: 1, value: 1 }] crash 4
D4 1000 SEEDS completed=882 failed=118 faults in completed seeds [34262, 7324, 7027, 7278, 777]
D4 FAILURE seed 7: bad send
D4 FAILURE seed 11: bad send
D4 FAILURE seed 15: bad send
D4 FAILURE seed 17: bad send
D4 FAILURE seed 23: bad send
D4 FAILURE seed 24: bad send
D4 FAILURE seed 31: bad send
D4 FAILURE seed 35: bad send
D4 FAILURE seed 52: bad send
D4 FAILURE seed 62: bad send
Error: Invariant q_inv is violated.
452 states generated, 41 distinct states found, 27 states left on queue.
~~~

## Cotas y arquitectura

Grafo independiente en phase5/graph.json y descripción de biblioteca en phase5/library.json. Máximo 2 elementos registrados (seq 1 y 2), uno pendiente simultáneamente, valor en 1..2 (la biblioteca de prueba usa value=seq), cuatro órdenes por paso; tres reintentos después del inicial, espera un Tick. Se conserva el resultado de cada identificador; los duplicados anteriores a next no se aceptan. Si hay un hueco se solicita Resync cuando el nodo cree estar conectado; si está lleno se marca full y se solicita Resync al poder hacerlo. No se elimina registro terminal para admitir más elementos. El modelo también incluye un elemento fuera de cota seq=3. Estado inicial sin pendientes y conexión supuesta activa.

Cuatro nodos en dos niveles: root/network (link), root/processing/accept (ingress), reply (settle), timer (retry). El generador recorre niveles y produce tipos Rust, lista acotada de cuatro órdenes y composición acíclica. Cada nodo recibe State y Event y devuelve State y una orden; None representa ausencia de orden. No se oculta decisión funcional en el cableado. Los tipos de Quint están escritos a mano como especificación independiente, y los de Rust se generan; esta es una limitación frente a una única declaración generada para ambos. El modelo externo usa elecciones no deterministas para duplicados, desorden, resultados perdidos/tardíos, conexión y cortes antes de guardar o antes de ejecutar; no reproduce la cola exacta ni el PRNG del crate.

## Condiciones Quint y significado

La especificación exacta está en [model.qnt](https://github.com/bugtracker-site/legendary-happiness/blob/076508d422c6e74d24797a0b0f98d55a05dbe2aa/phase5/model.qnt). Los contratos son funciones de postestado y orden, no una traducción automática de la implementación Rust.

| Condición o contrato | Lenguaje sencillo |
|---|---|
| link(s,e): e.kind==3 / e.kind==4 / e.kind==5 and not(s.online) | Desconexión registra offline y ordena reconectar; conexión registra online y resincroniza desde next; Tick offline vuelve a pedir conexión. Los demás eventos no cambian el nodo. |
| ingress(s,e): e.kind!=0 or e.id<s.next | Ignora eventos ajenos y elementos viejos. |
| ingress: e.id>2 or s.active!=0 | Hace visible saturación y, si online, pide resync, sin aceptar. |
| ingress: e.id>s.next | No procesa huecos; solicita resync cuando online. |
| ingress: rama restante | Acepta el siguiente en orden, asigna id=seq, conserva valor, inicializa intentos, y marca la plaza correspondiente pendiente. |
| settle: s.active>0 and e.id==s.active and (e.kind==1 or e.kind==2) | Solo la respuesta del pendiente puede confirmarlo o rechazarlo; no modifica los otros registros. |
| retry: s.active==0 or not(s.online) | No emite envíos sin pendiente ni si la conexión conocida está caída. |
| retry: s.tries==0 or (e.kind==5 and s.wait<=1) | Envía inicialmente o al vencimiento; conserva id y valor. |
| retry: s.tries>=4 | Tras el inicial y tres reintentos, marca desconocido, no rechazado. |
| retry: Tick restante | Disminuye espera sin enviar. |
| not(bad) | Ningún paso debe violar los chequeos acumulados de envío, orden o conservación. |
| bad: send.kind==1 and (not(s.online) or send.id!=s.active or send.value!=s.value or s.tries>4) | No se envía con conexión conocida caída, id/valor distintos o más intentos que el máximo. |
| bad: c==0 and send.kind==1 and not(physical) | No intentar enviar si el mundo físico está desconectado. **Violada.** |
| bad: s.next<app.next or s.next>app.next+1 | El siguiente identificador nunca retrocede ni avanza más de uno. |
| bad: app.one!=0 and s.one==0; app.two!=0 and s.two==0 | Un elemento registrado no desaparece. |
| app.next>=1, app.next<=3 | Cursor acotado. |
| (app.next>=2)==(app.one!=0); (app.next==3)==(app.two!=0) | Registros aceptados corresponden al prefijo del orden de secuencia. |
| (app.active==1)==(app.one==1); (app.active==2)==(app.two==1) | Un pendiente tiene su identificador y estado correspondiente. |
| app.active>=0, app.active<=2; app.tries>=0, app.tries<=4; app.wait>=0, app.wait<=1 | Cotas de actividad, intentos y espera. |
| app.one.in(0.to(4)), app.two.in(0.to(4)) | Cada registro tiene un estado válido. |
| app.one!=2 or a==1; app.two!=2 or b==1 | Confirmación solo si el servicio aplicó. |
| app.one!=3 or a==2; app.two!=3 or b==2 | Rechazo solo si el servicio rechazó. |

## D2, D3 y mutaciones

El muestreo usa las trazas ITF de Quint con semilla 0x505 y selecciona 5.000 posiciones por nodo con Random(505). Se introducen al ejecutable aislado los estados intermedios del oráculo, no salidas de Rust usadas como referencia. Distintas combinaciones efectivas: link 264, ingress 238, settle 209, retry 189. El oráculo cubre estados alcanzables del modelo acotado, no todas las combinaciones del tipo.

~~~
WORLD AST REJECTED 0 AST forbidden syntax: only free functions allowed
WORLD AST REJECTED 1 AST forbidden syntax: call must target free function in same file
WORLD AST REJECTED 2 AST forbidden syntax: call must target free function in same file
WORLD AST REJECTED 3 AST forbidden syntax: call must target free function in same file
WORLD AST REJECTED 4 AST forbidden syntax: only free functions allowed
WORLD AST REJECTED 5 AST forbidden syntax: expression outside allowlist (macro, unsafe, external path or other)
WORLD AST REJECTED 6 AST forbidden syntax: expression outside allowlist (macro, unsafe, external path or other)
WORLD AST REJECTED 7 AST forbidden syntax: expression outside allowlist (macro, unsafe, external path or other)
D3 DIRECT ITF 500 traces 8000 steps; all candidate states, committed states and orders compared
D2 link 5000 cases PASS 264 distinct input combinations
D2 ingress 5000 cases PASS 238 distinct input combinations
D2 settle 5000 cases PASS 209 distinct input combinations
D2 retry 5000 cases PASS 189 distinct input combinations
D5 DETECTED link online: false => online: true trace ('trace_0.itf.json', 12) input [0, 2, 1, 1, 1, 1, 1, 1, 0, 1, 3, 0, 0] expected [2, 1, 1, 1, 1, 0, 1, 0, 1, 2, 0, 0] got [2, 1, 1, 1, 1, 1, 1, 0, 1, 2, 0, 0]
D5 DETECTED link Op::Reconnect => Op::None trace ('trace_0.itf.json', 12) input [0, 2, 1, 1, 1, 1, 1, 1, 0, 1, 3, 0, 0] expected [2, 1, 1, 1, 1, 0, 1, 0, 1, 2, 0, 0] got [2, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0]
D5 DETECTED ingress e.id != s.next => false trace ('trace_1.itf.json', 3) input [1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 2, 2] expected [1, 0, 0, 0, 0, 1, 0, 0, 0, 3, 1, 0] got [2, 2, 2, 0, 0, 1, 0, 1, 0, 0, 0, 0]
D5 DETECTED ingress active: e.id => active: 1 trace ('trace_107.itf.json', 10) input [1, 2, 0, 1, 0, 0, 0, 3, 0, 1, 0, 2, 2] expected [3, 2, 2, 0, 0, 0, 3, 1, 0, 0, 0, 0] got [3, 1, 2, 0, 0, 0, 3, 1, 0, 0, 0, 0]
D5 DETECTED settle e.id == s.active => true trace ('trace_107.itf.json', 11) input [2, 3, 2, 2, 0, 0, 0, 3, 1, 0, 2, 1, 0] expected [3, 2, 2, 0, 0, 0, 3, 1, 0, 0, 0, 0] got [3, 0, 2, 0, 0, 0, 3, 3, 0, 0, 0, 0]
D5 DETECTED settle Status::Confirmed => Status::Rejected trace ('trace_10.itf.json', 13) input [2, 2, 1, 1, 2, 1, 0, 1, 0, 1, 1, 1, 0] expected [2, 0, 1, 0, 0, 0, 2, 0, 1, 0, 0, 0] got [2, 0, 1, 0, 0, 0, 3, 0, 1, 0, 0, 0]
D5 DETECTED retry s.tries >= 4 => s.tries >= 3 trace ('trace_127.itf.json', 10) input [3, 2, 1, 1, 3, 1, 1, 1, 0, 1, 5, 0, 0] expected [2, 1, 1, 4, 1, 1, 1, 0, 1, 1, 1, 1] got [2, 0, 1, 0, 0, 1, 4, 0, 1, 0, 0, 0]
D5 DETECTED retry id: s.active => id: 1 trace ('trace_107.itf.json', 15) input [3, 3, 2, 2, 0, 0, 1, 3, 1, 0, 4, 0, 0] expected [3, 2, 2, 1, 1, 1, 3, 1, 0, 1, 2, 2] got [3, 2, 2, 1, 1, 1, 3, 1, 0, 1, 1, 2]
D5 DETECTED COUNT 8 /8
D6 DETECTED checkpoint adapter lost checkpoint
D6 DETECTED id adapter corrupted id
D7 increasing delay [1, 2, 3, 4, 5, 6] unknown visible
~~~

D5: se cambia un nodo por vez, se aplica preflight AST, se compila, se localiza la discrepancia con el contrato aislado y se restaura el archivo. Cada línea indica traza, paso, entrada, esperado y obtenido. Los estados se codifican en orden next,active,value,tries,wait,online,one,two,full; luego kind,id,value del evento. El primer entero identifica el nodo en el runner. D6 altera temporalmente el código real del adaptador y comprueba fallo específico; se restaura y se repite la prueba sin mutación.

D7 en copia temporal: graph.json cambia retries=5 y delay creciente, nodes/retry.rs cambia límite a 6 y espera a tries+1, model.qnt cambia los mismos límites y las condiciones de cota. Se typecheckea y verifica con TLC; se comprueba una secuencia Rust de inicial y cinco reintentos con esperas [1,2,3,4,5,6] y Unknown. Las aserciones de sim.rs también necesitarían ajustar sus límites para una variante completa. No se reejecutaron D2–D6 para la variante. La violación física persiste.

## Líneas por archivo y decisiones fuera de nodos

Conteo de líneas físicas de archivos de fase 5 (excluye archivos históricos y evidencias; adaptador además sin comentarios). Los generados se cuentan según la salida del generador; una línea puede contener varias expresiones.

| Archivo | Clase | Líneas |
|---|---|---:|
| phase5/generated/types.rs | generado | 29 |
| phase5/generated/wire.rs | generado | 11 |
| phase5/nodes/link.rs | nodo | 9 |
| phase5/nodes/ingress.rs | nodo | 15 |
| phase5/nodes/settle.rs | nodo | 9 |
| phase5/nodes/retry.rs | nodo | 14 |
| phase5/src/adapter.rs | adaptador | 33 (32 sin comentario) |
| phase5/src/lib.rs | integración | 4 |
| phase5/src/main.rs | runner de pruebas | 12 |
| phase5/vendor/fake_service/src/lib.rs | biblioteca externa simulada | 35 |
| phase5/graph.json | declaración | 137 |
| phase5/library.json | declaración | 46 |
| phase5/Cargo.toml | configuración | 6 |
| phase5/vendor/fake_service/Cargo.toml | configuración | 4 |
| phase5/generate.py | generador | 44 |
| phase5/model.qnt | especificación manual | 93 |
| phase5/tests/sim.rs | pruebas | 68 |
| phase5/tests/run.py | pruebas | 152 |
| tools/ast/src/main.rs | compuerta ampliada | 115 |
| .github/workflows/phase5.yml | CI | 38 |
| .github/workflows/check.yml | CI anterior; solo exclusión del informe | 146 |

Decisiones fuera de nodos: selección del orden de composición por el generador a partir del grafo; conversión de eventos y órdenes; descarte del marcador None al despachar; lectura del checkpoint o estado inicial si no existe, codificación, escritura temporal, fsync y rename; persistir antes de ejecutar órdenes, propagar errores; secuencia de despacho; simulación de mundo externo (semillas, colas, conectividad, pérdida de respuestas, idempotencia de aplicación) y los puntos de interrupción impuestos por el test. Son mecanismos, no políticas de reintento, duplicado o secuencia. Sin embargo, el orden de persistencia/ejecución y la recepción del evento externo son parte de la garantía de reinicio: la pérdida de Disconnected invalida esa garantía y no se puede declarar que todas las decisiones relevantes estén encapsuladas en nodos comprobados. La prueba de mutación del adaptador demuestra también que las condiciones aisladas no bastan para probar la integración.

La ampliación del AST es opt-in --world; mantiene la política anterior como predeterminada. Admite tipos y literales de registros generados, acceso a campo nombrado, y rutas de dos componentes solo para variantes enumeradas. No acepta llamadas a métodos, ni a rutas externas, ni definición de tipos en el nodo. Los ocho abusos ejecutados incluyen macro de inclusión dentro de un campo, construcción de registro externo, acceso a fs/env, llamada a State::decode, llamada a método, definición de tipo y el bypass histórico. La compuerta PR previa no se extendió al directorio phase5/nodes; los nuevos nodos pasan el preflight y las pruebas de esta suite, no un flujo de PR nuevo.

## Intentos, desviaciones y limitaciones

1. [Primera ejecución](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51215647986): E0502 en fake_service por préstamo mutable e inmutable de self; se separó cálculo de seq. No se cambió ningún nodo para resolverlo.
2. [Segunda ejecución](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51215850988): QNT200 por precedencia de asignación y or; D4 ya detectó 118 semillas y D6 detectó ambas mutaciones. Se agrupó la expresión y se incorporó conectividad física explícita, conservando el fallo en lugar de asumir online=conexión física.
3. [Tercera ejecución](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51216451302): TLC y D4 confirmaron el defecto; D2 agotó 60 s al evaluar un gran and de expresiones; D3 y D5 pasaron. Se hizo observable el estado de cada etapa en ITF, y se comparó cada postestado aislado y orden con el mismo contrato Quint. No se redujo el número exigido de muestras ni se debilitó una condición.
4. [Cuarta ejecución](https://github.com/bugtracker-site/legendary-happiness/actions/runs/51217025424): resultados de la tabla. Se conservaron los cuatro nodos originales (un intento de implementación cada uno, aparte de mutaciones temporales y cambio experimental D7). No se reescribieron para ocultar D1/D4. Una actualización de referencia chocó con un commit de capturas del CI anterior; se recreó el commit sobre la cabeza actual sin sobrescribir capturas.

No se modela/proporciona una garantía de progreso eventual con fallos infinitos; ni entrega exactamente una vez de eventos de conexión; ni recuperación demostrada ante todos los cortes de energía, fallos de disco o concurrencia. Los cortes en D4 se inyectan en el arnés y se recarga el checkpoint real, no se mata un proceso del SO en cada instrucción. Se simula un único servicio persistente durante la ejecución, no su reinicio. La idempotencia depende de la garantía de la biblioteca. Valores independientes del seq, cola explícita de mensajes, límites de memoria de la biblioteca, respuestas tardías después de Unknown y recuperación de red con un handshake durable requerirían condiciones y pruebas adicionales. Los 882 casos sin fallo observado no prueban seguridad universal. D1 detuvo exploración en contraejemplo, no completó el espacio. El resultado adverso es precisamente la evidencia decisiva solicitada.

**REPLANTEAR**: no basta con concordancia entre dos modelos de transición. Debe formalizarse la frontera de persistencia y el estado físico de conexión antes de poder afirmar la garantía de reinicio. No se modifica main ni el código del visor en esta fase.
