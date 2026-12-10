# Evidencias del Laboratorio 1

Recopilación del 10 de diciembre de 2026. Las capturas son las imágenes originales aportadas durante la práctica; no se han recreado resultados. Los informes posteriores corresponden a ejecuciones guardadas después de las correcciones.

La bitácora indica los apartados todavía pendientes. No se afirma una entrega completa ni cero incidencias globales de Sonar: queda la revisión S4502. La demostración del commit bloqueado por Semgrep es una comprobación nueva en un repositorio temporal, no una captura histórica.

En las copias públicas de los logs de Gitleaks se escribe [REDACTED] sin comillas; el JSON público de Sonar omite el identificador interno de la incidencia. Se normalizan saltos de línea, colores ANSI y espacios finales. Son ajustes de publicación documentados para evitar que los marcadores o identificadores se confundan con nuevas credenciales. Los resultados, las reglas y los recuentos se mantienen; las copias originales quedan en el archivo local.

## Cómo comprobar los resultados

- `sha256sum -c SHA256SUMS-evidencias`: verifica que estos archivos coinciden con la recopilación. Una huella no prueba que una conclusión sea correcta.
- `escaneo-despues-alcance.json`: identifica el commit y el alcance del escaneo limpio.
- `grype-despues.json` y `trivy-despues.json`: permiten comprobar que las listas de vulnerabilidades están vacías.
- `pr-dependencias-tests.txt` y `pr-dependencias-cobertura.txt`: quince pruebas y 97 % total.
- `codeql-fixed-main-tras-pr8.json`: cuatro alertas en estado Fixed. El fichero de alertas abiertas contiene una lista vacía.
- `sonar-issues-main-tras-pr8.json`: conserva la incidencia CSRF pendiente. No se confunde con el Quality Gate del PR.
- `gitleaks-historial.json`: los valores están ocultos; contiene las dos apariciones ficticias de la regla propia.

## Índice de archivos

| Archivo | Tipo |
|---|---|
| [grype-antes.txt](grype-antes.txt) | Informe o resultado guardado |
| [grype-despues.txt](grype-despues.txt) | Informe o resultado guardado |
| [grype-despues.json](grype-despues.json) | Informe o resultado guardado |
| [trivy-antes.txt](trivy-antes.txt) | Informe o resultado guardado |
| [trivy-despues.txt](trivy-despues.txt) | Informe o resultado guardado |
| [trivy-despues.json](trivy-despues.json) | Informe o resultado guardado |
| [sbom.cyclonedx.json](sbom.cyclonedx.json) | Informe o resultado guardado |
| [sbom-despues.cyclonedx.json](sbom-despues.cyclonedx.json) | Informe o resultado guardado |
| [reportaudit.openvex.json](reportaudit.openvex.json) | Informe o resultado guardado |
| [escaneo-despues-alcance.json](escaneo-despues-alcance.json) | Informe o resultado guardado |
| [pip-audit-dependencias-corregidas.json](pip-audit-dependencias-corregidas.json) | Informe o resultado guardado |
| [pr-dependencias-cobertura.txt](pr-dependencias-cobertura.txt) | Informe o resultado guardado |
| [pr-dependencias-tests.txt](pr-dependencias-tests.txt) | Informe o resultado guardado |
| [codeql-alertas-main-tras-pr8.json](codeql-alertas-main-tras-pr8.json) | Informe o resultado guardado |
| [codeql-fixed-main-tras-pr8.json](codeql-fixed-main-tras-pr8.json) | Informe o resultado guardado |
| [sonar-issues-main-tras-pr8.json](sonar-issues-main-tras-pr8.json) | Informe o resultado guardado |
| [sonar-gate-pr8-7ae36d0.json](sonar-gate-pr8-7ae36d0.json) | Informe o resultado guardado |
| [dependabot-alertas-despues.json](dependabot-alertas-despues.json) | Informe o resultado guardado |
| [semgrep-commit-bloqueado-demostracion.txt](semgrep-commit-bloqueado-demostracion.txt) | Informe o resultado guardado |
| [gitleaks-instalacion-sha256.txt](gitleaks-instalacion-sha256.txt) | Informe o resultado guardado |
| [gitleaks-codigo-default.txt](gitleaks-codigo-default.txt) | Informe o resultado guardado |
| [gitleaks-historial-default.txt](gitleaks-historial-default.txt) | Informe o resultado guardado |
| [gitleaks-codigo-custom.txt](gitleaks-codigo-custom.txt) | Informe o resultado guardado |
| [gitleaks-historial-custom.txt](gitleaks-historial-custom.txt) | Informe o resultado guardado |
| [gitleaks-historial.json](gitleaks-historial.json) | Informe o resultado guardado |
| [gitleaks-historial-baseline.txt](gitleaks-historial-baseline.txt) | Informe o resultado guardado |
| [01_main_bloqueada_sin_revision.png](01_main_bloqueada_sin_revision.png) | Captura original |
| [02_revision_companero_pipeline.png](02_revision_companero_pipeline.png) | Captura original |
| [03_pipeline_fusionado.png](03_pipeline_fusionado.png) | Captura original |
| [04_pipeline_main_correcto.png](04_pipeline_main_correcto.png) | Captura original |
| [05_codeql_antes_cuatro_alertas.png](05_codeql_antes_cuatro_alertas.png) | Captura original |
| [06_codeql_exposicion_parcial_en_log.png](06_codeql_exposicion_parcial_en_log.png) | Captura original |
| [07_sonar_antes_seis_incidencias.png](07_sonar_antes_seis_incidencias.png) | Captura original |
| [08_sonar_antes_detalle.png](08_sonar_antes_detalle.png) | Captura original |
| [09_sonar_cero_hotspots_pendientes.png](09_sonar_cero_hotspots_pendientes.png) | Captura original |
| [10_semgrep_antes_tres_avisos.png](10_semgrep_antes_tres_avisos.png) | Captura original |
| [11_dependabot_antes_trece_alertas.png](11_dependabot_antes_trece_alertas.png) | Captura original |
| [12_instalacion_herramientas_sha256.png](12_instalacion_herramientas_sha256.png) | Captura original |
| [13_sbom_antes_inventario.png](13_sbom_antes_inventario.png) | Captura original |
| [14_grype_antes_trece_hallazgos.png](14_grype_antes_trece_hallazgos.png) | Captura original |
| [15_trivy_antes_resumen.png](15_trivy_antes_resumen.png) | Captura original |
| [16_trivy_antes_detalle.png](16_trivy_antes_detalle.png) | Captura original |
| [17_dependabot_flask_cambios_propuestos.png](17_dependabot_flask_cambios_propuestos.png) | Captura original |
| [18_pr8_cobertura_antes.png](18_pr8_cobertura_antes.png) | Captura original |
