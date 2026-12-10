# Laboratorio 1 — Bitácora de auditoría de la cadena de suministro

- **Autor:** Alex Navarro de la Torre
- **Repositorio:** https://github.com/AlexNavarroDLT/reportaudit-lab
- **Entorno:** Windows con VS Code; proyecto y herramientas en Ubuntu 24.04 mediante WSL2; Python 3.12.3.
- **Estado de esta copia:** borrador de recopilación, actualizado el 10/12/2026. Las partes pendientes se indican expresamente.

La primera parte conserva la estructura de la plantilla original. Su numeración corresponde a una versión anterior: la auditoría manual B es la parte C de la guía completa v1.3. La recopilación utiliza las notas y capturas guardadas durante la práctica y los informes posteriores; no pretende ser una anotación contemporánea de pasos que se reconstruyen ahora. Los cambios y la redacción han contado con asistencia de IA y deben ser revisados por el estudiante antes de la entrega.

## Parte B — Auditoría manual (antes de usar ninguna herramienta)

| # | Función | Línea original | Sospecha | Source | Sink |
|---|---|---|---|---|---|
| 1 | buscar_reportes_cliente | 42 | La consulta concatena el cliente y confunde sus datos con SQL. | cliente de la URL → request.args → nombre_cliente | cursor.execute(query) |
| 2 | convertir_a_pdf | 51 | El nombre de archivo llega a una orden de shell. | archivo de la URL → nombre_archivo | os.system(comando) |
| 3 | cargar_configuracion | 33 | yaml.Loader permite etiquetas y objetos de Python. | Contenido del archivo YAML local | yaml.load(f, Loader=yaml.Loader) |
| 4 | hash_password_legacy | 57 | MD5 es rápido y no utiliza sal. | Argumento password | hashlib.md5(password.encode()) |
| 5 | NOTIFICATION_API_KEY y SMTP_PASSWORD | 21–22 | Las credenciales están escritas en el código y pasan al historial. | Constantes del programa | Código fuente, Git y posible uso externo |

**Impacto en el negocio.** La consulta podría devolver reportes ajenos; además, un nombre legítimo con apóstrofo producía un fallo. La shell permitiría actuar con los permisos del servicio. El YAML sería peligroso si alguien pudiera alterar el archivo de configuración: no se ha demostrado una entrada YAML remota. MD5 facilita probar contraseñas candidatas si se obtiene una lista de hashes. Una credencial válida publicada permitiría suplantar al servicio; las de este ejercicio son ejemplos ficticios.

La prueba con `o'brien_ltd` mostró el error de SQL original. La prueba de comandos imprimió `PRUEBA_INYECCION` aunque `wkhtmltopdf` no estaba instalado: el fallo del conversor no impedía ejecutar la segunda orden. Con PyYAML, `!!python/tuple [1, 2]` se convirtió en una tupla usando Loader y produjo ConstructorError usando safe_load. Esta última prueba demuestra la diferencia de constructores; no se ejecutó una carga dañina.

El comentario verde sobre PyYAML explicaba por qué se había añadido Loader tras una actualización, pero no hacía seguro ese cargador. La corrección conserva la carga de configuración y usa `yaml.safe_load`.

## Matriz de detección

| Hallazgo | Manual | IDE sin conexión | IDE conectado | Sonar Cloud | CodeQL | Semgrep | Trivy |
|---|---|---|---|---|---|---|---|
| H1 Inyección SQL | ✓ | ✗ | ✗ | ✓ | ✓ | ✗ | n/a |
| H2 Inyección de comandos | ✓ | ✗ | ✗ | ✓ | ✓ | ✗ | n/a |
| H3 YAML inseguro | ✓ | ✗ | ✗ | ✗ | ✗ | ✓ | n/a |
| H4 MD5 para contraseñas | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | n/a |
| H5 API key escrita en código | ✓ | ✗ | ✗ | ✗ | ✗* | ✗ | ✗ |
| H6 Contraseña SMTP en código | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ |

**Reglas y alcance.** IDE detectó `python:S4790` (hash) y `python:S2068` (password); conectado añadió la detección específica del secreto SMTP. Sonar Cloud añadió los recorridos de inyección SQL y comandos. CodeQL identificó `py/sql-injection`, `py/command-line-injection`, `py/weak-sensitive-data-hashing` y `py/clear-text-logging-sensitive-data`. Semgrep produjo `avoid-pyyaml-load`, `insecure-hash-algorithm-md5` y `md5-used-as-password` con los conjuntos p/python y p/secrets de la configuración.

*CodeQL detectó el registro parcial de la API key en el log, no la constante hardcoded como tal. Por eso H5 no se marca como detectado por esa alerta. Los tres avisos de Semgrep corresponden a dos tipos de problema, YAML y MD5. La matriz describe las ejecuciones observadas, no todo lo que cada herramienta podría detectar con otras reglas. Trivy se usó para dependencias y secretos; n/a significa que no se evaluó ese tipo de SAST.

**Conclusión.** Ningún motor encontró todo. Las reglas locales, los recorridos entre funciones y el análisis de paquetes cubren problemas diferentes. Un resultado limpio necesita interpretarse según lo que realmente se analizó.

## Parte J — SBOM: el iceberg medido

| Dato | Antes | Después de las correcciones |
|---|---|---|
| Dependencias directas | Flask 3.0.0 y PyYAML 6.0.3 | Flask 3.1.3 y PyYAML 6.0.3 |
| Bibliotecas Python inventariadas | 9 | 9: 8 de ejecución y coverage de pruebas |
| Bibliotecas GitHub Actions | 4 | 5, al añadir setup-python para las pruebas |
| Componentes de tipo file | 2 | 3, al añadir requirements-test.txt |
| Total del array components | 15 | 17 |
| Formato | CycloneDX 1.7 | CycloneDX 1.7 |

La captura de Syft inicial mostraba 13 paquetes: 9 Python y 4 acciones. El JSON también contiene dos componentes de tipo archivo, por eso el total del array es 15. El SBOM posterior se generó desde un archivo limpio del commit `ad74a15`, sin venv ni tools, e incluye el manifiesto de pruebas. No se debe interpretar el aumento del total como un aumento de vulnerabilidades.

Flask y PyYAML son decisiones directas del proyecto. Jinja2 y Werkzeug llegan a través de Flask, como indican los comentarios `# via flask` del lockfile. Colorama aparecía inicialmente con una condición de Windows; el lockfile posterior se resolvió en Ubuntu/Python 3.12. La comparación debe tener en cuenta ese alcance de plataforma.

## Parte J — Triage de vulnerabilidades de dependencias (Grype)

| Paquete | Versión inicial | Origen | GHSA | Severidad | Parche indicado | Análisis de aplicabilidad | Decisión |
|---|---|---|---|---|---|---|---|
| werkzeug | 3.0.1 | Transitiva de Flask | GHSA-2g68-c3qc-8985 | High | 3.0.3 | Depurador desactivado en el arranque documentado (debug=False). VEX limitado a ese caso. | Actualizar; completado en PR #22 |
| werkzeug | 3.0.1 | Transitiva de Flask | GHSA-q34m-jh98-gwm2 | Medium | 3.0.6 | No hay rutas de carga multipart ni uso de request.form en el código revisado. Se actualiza como prevención. | Actualizar; completado en PR #22 |
| jinja2 | 3.1.2 | Transitiva de Flask | GHSA-h75v-3vvj-5mfj | Medium | 3.1.4 | El servicio responde JSON; no se observa renderizado de plantillas ni uso de sandbox/xmlattr. Se actualiza igualmente. | Actualizar; completado en PR #22 |
| jinja2 | 3.1.2 | Transitiva de Flask | GHSA-h5c8-rqwp-cp95 | Medium | 3.1.3 | El servicio responde JSON; no se observa renderizado de plantillas ni uso de sandbox/xmlattr. Se actualiza igualmente. | Actualizar; completado en PR #22 |
| werkzeug | 3.0.1 | Transitiva de Flask | GHSA-f9vj-2wh5-fj8j | Medium | 3.0.6 | Los avisos de safe_join afectan rutas y casos de Windows; la ejecución observada es WSL/Linux y no usa esa función explícitamente. Se actualiza. | Actualizar; completado en PR #22 |
| werkzeug | 3.0.1 | Transitiva de Flask | GHSA-29vq-49wr-vm6x | Medium | 3.1.6 | Los avisos de safe_join afectan rutas y casos de Windows; la ejecución observada es WSL/Linux y no usa esa función explícitamente. Se actualiza. | Actualizar; completado en PR #22 |
| werkzeug | 3.0.1 | Transitiva de Flask | GHSA-hgf8-39gv-g3f2 | Medium | 3.1.4 | Los avisos de safe_join afectan rutas y casos de Windows; la ejecución observada es WSL/Linux y no usa esa función explícitamente. Se actualiza. | Actualizar; completado en PR #22 |
| jinja2 | 3.1.2 | Transitiva de Flask | GHSA-q2x7-8rv6-6q7h | Medium | 3.1.5 | El servicio responde JSON; no se observa renderizado de plantillas ni uso de sandbox/xmlattr. Se actualiza igualmente. | Actualizar; completado en PR #22 |
| jinja2 | 3.1.2 | Transitiva de Flask | GHSA-cpwx-vrp4-4pq7 | Medium | 3.1.6 | El servicio responde JSON; no se observa renderizado de plantillas ni uso de sandbox/xmlattr. Se actualiza igualmente. | Actualizar; completado en PR #22 |
| werkzeug | 3.0.1 | Transitiva de Flask | GHSA-87hc-h4r5-73f7 | Medium | 3.1.5 | Los avisos de safe_join afectan rutas y casos de Windows; la ejecución observada es WSL/Linux y no usa esa función explícitamente. Se actualiza. | Actualizar; completado en PR #22 |
| werkzeug | 3.0.1 | Transitiva de Flask | GHSA-g6x2-hccm-hh4m | Medium | 3.1.9 | Los avisos de safe_join afectan rutas y casos de Windows; la ejecución observada es WSL/Linux y no usa esa función explícitamente. Se actualiza. | Actualizar; completado en PR #22 |
| jinja2 | 3.1.2 | Transitiva de Flask | GHSA-gmj6-6f8f-6699 | Medium | 3.1.5 | El servicio responde JSON; no se observa renderizado de plantillas ni uso de sandbox/xmlattr. Se actualiza igualmente. | Actualizar; completado en PR #22 |
| flask | 3.0.0 | Directa | GHSA-68rp-wp8r-4726 | Low | 3.1.3 | No se usan sesiones en las rutas revisadas. Se actualiza Flask para incorporar el parche. | Actualizar; completado en PR #22 |

Grype encontró 13 coincidencias: una High, once Medium y una Low. Dependabot y Trivy mostraron el mismo total inicial. “Fixed in” indicaba que había una versión con parche, no que la versión instalada ya estuviera corregida. Los identificadores y las cifras corresponden al momento del análisis guardado.

**VEX:** [reportaudit.openvex.json](evidencias/reportaudit.openvex.json). Para CVE-2024-34069 en Werkzeug 3.0.1 se documentó `not_affected` únicamente en el arranque `python app/servicio.py`, porque `debug=False` no activa el depurador afectado. Hay que revisar la declaración si cambia ese arranque. El VEX no cubre los otros avisos y se conserva como evidencia del triage anterior; la dependencia se actualizó igualmente.

## Parte L y M — Antes y después

| Medida | Antes | Después verificado |
|---|---|---|
| Semgrep en app/ | 3 avisos | 0; hook y análisis completos superados |
| CodeQL abierto en main | 4 | 0 abiertas; 4 Fixed |
| Sonar Cloud, incidencias de seguridad main | 6 | 1: revisión CSRF S4502 pendiente |
| Security Hotspots por revisar | 0 | 0 en la vista específica; no significa cero incidencias |
| Grype sobre SBOM | 13 | 0 |
| Trivy, vulnerabilidades | 13 | 0 |
| Dependabot abierto | 13 | 0 |
| Pruebas de regresión | No existía suite | 15 superadas |
| Cobertura de la suite | Sin informe | 97 % total; módulo 100 %, servicio 92 % |

Las correcciones de código entraron en [PR #8](https://github.com/AlexNavarroDLT/reportaudit-lab/pull/8), aprobado y fusionado. Las dependencias se integraron en [PR #22](https://github.com/AlexNavarroDLT/reportaudit-lab/pull/22), también aprobado, con un lockfile coherente y hashes. Se consolidaron las propuestas de los PR de Dependabot #3, #4 y #5 para conservar la instalación con verificación de hashes.

La consulta usa parámetros; el YAML usa safe_load; el conversor recibe una lista de argumentos sin shell y valida un nombre acotado; scrypt utiliza una sal aleatoria; las credenciales se leen del entorno y no se registran. Las pruebas incluyen cliente con apóstrofo, entrada con forma de SQL, etiquetas YAML no permitidas, nombres de archivo peligrosos, sales distintas y respuestas HTTP.

No se ha comprobado una conversión PDF real: wkhtmltopdf no está instalado y su invocación se verifica con mocks. El hash scrypt no es compatible con los antiguos MD5; una aplicación con usuarios reales necesitaría una migración mediante cambio de contraseña. El servicio sigue siendo un ejemplo local, no una API preparada para producción.

**Revisión CSRF pendiente.** Sonar señala la creación de la aplicación Flask. No hay sesiones ni cookies de autenticación en este ejemplo, pero `/convertir` crea un archivo mediante GET. No se ha marcado el aviso como corregido ni se ha desactivado la regla. La memoria debe mantener esa limitación hasta resolver la revisión.

## Parte O — Secretos en el historial

| Escaneo con Gitleaks 8.30.1 | Hallazgos |
|---|---|
| Código actual, reglas por defecto | 0 |
| Historial, reglas por defecto | 1: API key genérica |
| Código actual, regla propia | 0 |
| Historial, regla propia | 2: API key y contraseña SMTP |
| Historial con baseline de fingerprints exactos | 0 sin tratar |

Se verificó el SHA-256 oficial de Gitleaks antes de ejecutarlo. La regla propia extiende las reglas por defecto y localiza las asignaciones de `NOTIFICATION_API_KEY` y `SMTP_PASSWORD`. El informe JSON oculta los valores. `.gitleaksignore` registra solo las dos apariciones ficticias del commit inicial; no desactiva la regla ni ignora futuros secretos.

Borrar una línea del código actual no la borra de Git. Si una credencial fuera real, habría que revocarla y sustituirla en su proveedor. En este ejercicio no se ha afirmado una revocación real: los valores estaban sembrados como ejemplos. La configuración está preparada en [PR #24](https://github.com/AlexNavarroDLT/reportaudit-lab/pull/24), pendiente de su integración al redactar esta copia.

También se guardó una demostración controlada de un commit realmente bloqueado por Semgrep: se utilizó un repositorio temporal, el mismo hook y una función YAML insegura. El commit terminó con código 1 y no se creó HEAD. No se hizo push ni se saltó el hook. Es una comprobación posterior, diferenciada de las capturas originales.

## Parte P — Puertas obligatorias

| Check | Ejecución verificada | Obligatorio en main al redactar esta copia |
|---|---|---|
| SAST - SonarQube Cloud | Correcta | Sí |
| SAST - CodeQL | Correcta | Sí |
| SCA - pip-audit | Correcta en PR #28 | Pendiente |
| Secretos - Gitleaks | Correcta en PR #28 | Pendiente |

Secret scanning y push protection están activados. [PR #28](https://github.com/AlexNavarroDLT/reportaudit-lab/pull/28) añade las dos puertas y hace que el job de Sonar espere el resultado del Quality Gate. Quedan pendientes su revisión/fusión, el PR de prueba SCA cerrado sin fusionar y la actualización de los checks requeridos. No se afirma todavía que esas puertas ya bloqueen main.

La idea de ratchet consiste en corregir primero el estado inicial y después exigir que no se vuelva atrás. Dependabot propone actualizaciones; el check SCA decide si el cambio cumple la condición de entrada.

## Parte Q — Canal privado y política

La política está preparada en [PR #25](https://github.com/AlexNavarroDLT/reportaudit-lab/pull/25), con soporte declarado hasta 2032-12-31, plazos de respuesta y enlace de aviso privado. El canal privado está activado. El informe del compañero, su aceptación como borrador y la actividad recíproca todavía no se han realizado.

| Dato del simulacro | Estado |
|---|---|
| Informante previsto | Edycampos13; participación real pendiente |
| Identificador GHSA | Pendiente de informe privado |
| Debilidad | CWE-89 |
| Versiones | Propuesta: afectadas < 1.0.0, corregida 1.0.0 |
| CVSS | Debe acordarse según la exposición; no se ha fijado un resultado final |
| Publicación / CVE | No se publicará ni se solicitará CVE en el simulacro |

Un Issue público expondría los detalles antes de coordinar la corrección. El canal privado permite comprobar el informe, preparar el parche y acordar la divulgación. Este simulacro trata una corrección ya integrada y no demuestra explotación activa.

## Parte R — Publicación y verificación

[PR #26](https://github.com/AlexNavarroDLT/reportaudit-lab/pull/26) prepara la release con el código de la etiqueta, SBOM CycloneDX, SHA256SUMS y dos bundles Sigstore. Las acciones están fijadas por commits obtenidos de sus repositorios oficiales. Solo el job de publicación tiene los permisos de escritura necesarios.

| Comprobación | Resultado |
|---|---|
| Release v1.0.0 publicada | Pendiente |
| sha256sum -c SHA256SUMS | Pendiente |
| gh attestation verify del paquete | Pendiente |
| Verificación de la atestación del SBOM | Pendiente |
| Rechazo de un archivo manipulado | Pendiente |

No se ha creado una etiqueta antes de integrar y revisar el workflow. Las huellas detectan diferencias de contenido; las atestaciones añaden una firma vinculada al repositorio y al proceso que produjo el archivo. Ninguna de esas comprobaciones prueba por sí sola que la lógica del programa sea segura.

## Parte S — OpenSSF Scorecard

El workflow está preparado en [PR #27](https://github.com/AlexNavarroDLT/reportaudit-lab/pull/27). Todavía no hay una puntuación verificada de main ni cinco checks con peor nota que puedan presentarse como resultados. Se completarán después de integrar y ejecutar el workflow.

Al interpretar los resultados distinguiré prácticas de proceso de vulnerabilidades: un repositorio reciente puede recibir poca puntuación en Maintained sin que eso demuestre un fallo explotable. También hay checks que necesitan información no disponible con un token de lectura; no se debe sustituir “sin datos” por una conclusión de seguridad.

## Parte T — Expediente de evidencias

El expediente debe vincular doce requisitos con archivos, PRs, ejecuciones o atestaciones reales e indicar cómo comprobarlos. La release, el simulacro y Scorecard siguen pendientes y no se presentarán como completados. El borrador privado solo podrá consultarse por las personas autorizadas. El expediente no equivale a una declaración de conformidad ni a marcado CE.

El backlog se creó al conciliar el trabajo previo con la guía completa, no al comienzo de la práctica. El historial conserva esa circunstancia: no se han fabricado Issues antiguos ni separado retrospectivamente el PR #2 que agrupó plantilla inicial, Semgrep y Dependabot.

## Preguntas de comprobación

1. **Windows, Ubuntu y GitHub.** Windows contiene la interfaz de VS Code y el navegador. Ubuntu/WSL contiene el proyecto, Python, el entorno virtual y los binarios. GitHub guarda el repositorio y ejecuta Actions. Trabajar en el disco de Ubuntu evita mezclar rutas y reduce los problemas de permisos y rendimiento; la copia aislada de preparación en Windows no sustituye al proyecto del alumno.

2. **Directa y transitiva.** Flask y PyYAML figuran en requirements.in porque el proyecto las eligió. Jinja2 y Werkzeug llegan a través de Flask. El SBOM inventaría ambas clases; el comentario # via ayuda a explicar su origen.

3. **Source y sink.** Source es la entrada que puede controlar alguien externo; sink es la operación peligrosa. En /reportes, request.args recibe cliente y lo pasa a buscar_reportes_cliente. El destino era cursor.execute con SQL concatenado. La parametrización mantiene el dato separado de la instrucción.

4. **El apóstrofo.** o'brien_ltd rompía la delimitación de la cadena en la consulta original. Eso demuestra mezcla entre datos y sintaxis, aunque un error aislado no demuestra por sí solo todos los efectos posibles de explotación. Después, el mismo nombre devuelve el registro esperado y la prueba de entrada SQL se trata como texto.

5. **El hook.** Semgrep puede impedir el commit antes de que llegue a GitHub, por lo que acorta el tiempo hasta detectar un problema. Solo funciona en las máquinas donde está instalado y con sus reglas; por eso también hacen falta los controles remotos.

6. **Resultados diferentes.** No es automáticamente un error. En este proyecto Semgrep detectó YAML y MD5; CodeQL añadió los recorridos SQL/comandos y el log; Sonar detectó SMTP. Los objetivos y las reglas cambian. La matriz evita atribuir a una herramienta un hallazgo diferente al que realmente mostró.

7. **Código y paquetes.** CodeQL analiza nuestro código, mientras Dependabot compara versiones de dependencias con avisos conocidos. Corregir una consulta no cambia Werkzeug. Actualizar Flask no parametriza la consulta. Se necesitaron cambios separados.

8. **Secretos.** Eliminar una constante evita su exposición en la versión actual, pero las copias anteriores siguen existiendo. Una credencial real requiere revocación y sustitución. En este laboratorio los ejemplos son ficticios, por lo que no se inventa una operación en un proveedor.

9. **VEX.** Un VEX identifica producto, versión, vulnerabilidad, estado y justificación revisable. No es una exclusión sin explicación. El nuestro limita la conclusión sobre CVE-2024-34069 al arranque con debug=False; si se activa el depurador, esa conclusión debe revisarse.

10. **Verificación del instalador.** Se calcula SHA-256 y se compara con el publicado antes de extraer o ejecutar el binario. Eso permite detectar una descarga distinta de la publicada. Si el origen o su proceso de publicación están comprometidos, un binario malicioso puede tener una huella coincidente. El caso de Trivy explicado en la guía muestra por qué fijar un tag no garantiza inmutabilidad: se añadieron commits completos, revisión y mínimo privilegio.

11. **Código e historial.** La versión corregida lee el entorno y no contiene asignaciones literales de las credenciales. Git conserva el commit inicial y Gitleaks lo encuentra. El baseline reconoce apariciones concretas ya tratadas; no sustituye la revocación cuando se trate de un secreto real.

12. **Ratchet.** Al principio había trece vulnerabilidades de paquetes. Exigir pip-audit desde el primer cambio habría bloqueado incluso la preparación de herramientas. Primero se corrigieron versiones y se comprobó cero; después se prepara la condición obligatoria para impedir regresiones.

13. **Alerta y check.** Dependabot avisa de un problema en la rama principal y puede proponer un PR. pip-audit dentro de un check requerido evalúa el lockfile del cambio y hace fallar esa condición antes del merge. Una alerta informativa y una puerta de entrada no son lo mismo.

14. **Atestaciones.** gh attestation verify comprueba la firma y que la identidad declarada corresponda al repositorio permitido, además del contenido del archivo. SHA256SUMS solo compara huellas: si alguien sustituyera archivo y lista, esa comprobación no bastaría. La ejecución concreta de ambas verificaciones sigue pendiente en esta copia.

15. **Divulgación privada.** El investigador no debe adelantar públicamente los detalles de un fallo antes de coordinar la corrección. SECURITY.md señala el canal, las versiones soportadas y el proceso de respuesta. El borrador permite conservar la información con acceso limitado.

16. **Maintained.** Una nota baja puede describir la falta de historial de actividad de un proyecto nuevo. No es una prueba de vulnerabilidad. Se debe leer qué mide el check y compararlo con la edad y el uso del repositorio. La nota real de este repositorio se anotará cuando termine Scorecard.

17. **Comparación con B5 de la Práctica 2.** Pendiente de incorporar la respuesta original del alumno. Ya existen pruebas de SAST, SCA, SBOM, revisión y correcciones; quedan por contrastar la release, la divulgación y Scorecard. No se inventa qué evidencias había imaginado el alumno en su respuesta anterior.
