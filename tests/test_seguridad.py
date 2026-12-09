"""Regresiones de seguridad con SQLite temporal y procesos simulados."""

import contextlib
import hashlib
import io
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import reporte_auditoria as negocio
import servicio


class ConfiguracionTests(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)
        self.ruta = Path(self.temporal.name) / "config.yaml"

    def test_configuracion_ordinaria(self):
        self.ruta.write_text("servicio:\n  nombre: ReportAudit\n  puerto: 8080\n", encoding="utf-8")
        config = negocio.cargar_configuracion(self.ruta)
        self.assertEqual(config["servicio"]["nombre"], "ReportAudit")
        self.assertEqual(config["servicio"]["puerto"], 8080)

    def test_rechaza_etiquetas_de_objetos_python(self):
        self.ruta.write_text("!!python/tuple [1, 2]", encoding="utf-8")
        with self.assertRaises(yaml.constructor.ConstructorError):
            negocio.cargar_configuracion(self.ruta)


class ConsultaTests(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)
        self.ruta = str(Path(self.temporal.name) / "reportes.db")
        conexion = sqlite3.connect(self.ruta)
        try:
            conexion.execute("CREATE TABLE reportes (id INTEGER, cliente TEXT, monto REAL)")
            conexion.executemany("INSERT INTO reportes VALUES (?, ?, ?)", [
                (1, "acme_corp", 100.0),
                (2, "acme_corp", 200.0),
                (3, "o'brien_ltd", 700.0),
            ])
            conexion.commit()
        finally:
            conexion.close()

    def test_busca_solo_el_cliente_solicitado(self):
        filas = negocio.buscar_reportes_cliente("acme_corp", self.ruta)
        self.assertEqual([f[0] for f in filas], [1, 2])

    def test_nombre_con_apostrofo(self):
        self.assertEqual(negocio.buscar_reportes_cliente("o'brien_ltd", self.ruta),
                         [(3, "o'brien_ltd", 700.0)])

    def test_texto_sql_no_altera_la_consulta(self):
        self.assertEqual(negocio.buscar_reportes_cliente("acme_corp' OR '1'='1", self.ruta), [])
        self.assertEqual(len(negocio.buscar_reportes_cliente("acme_corp", self.ruta)), 2)

    def test_cliente_inexistente(self):
        self.assertEqual(negocio.buscar_reportes_cliente("inexistente", self.ruta), [])


class ConversionTests(unittest.TestCase):
    def test_archivo_valido_se_pasa_como_argumento_sin_shell(self):
        with patch.object(negocio.subprocess, "run") as ejecutar:
            self.assertEqual(negocio.convertir_a_pdf("Informe_2026-01.html"), "Informe_2026-01.html.pdf")
        ejecutar.assert_called_once_with(
            ["wkhtmltopdf", "Informe_2026-01.html", "Informe_2026-01.html.pdf"],
            check=True, shell=False,
        )

    def test_rechaza_inyecciones_rutas_opciones_y_nombres_excesivos(self):
        entradas = [
            "", ".html", "informe.txt", "-opcion.html", "../informe.html",
            "/tmp/informe.html", "a b.html", "á.html", "a\n.html",
            "informe.html;echo PRUEBA_INYECCION;#", "a&b.html",
            "a$(echo prueba).html", "0" * 100000 + ".html",
        ]
        for entrada in entradas:
            with self.subTest(entrada=entrada[:50]), patch.object(negocio.subprocess, "run") as ejecutar:
                with self.assertRaises(ValueError):
                    negocio.convertir_a_pdf(entrada)
                ejecutar.assert_not_called()

    def test_no_anuncia_exito_si_falla_el_conversor(self):
        with patch.object(negocio.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "wkhtmltopdf")):
            with self.assertRaises(subprocess.CalledProcessError):
                negocio.convertir_a_pdf("informe.html")


class CredencialesTests(unittest.TestCase):
    def test_scrypt_usa_sales_distintas_y_formato_verificable(self):
        clave = "contraseña ficticia de prueba"
        primero = negocio.hash_password_legacy(clave)
        segundo = negocio.hash_password_legacy(clave)
        self.assertNotEqual(primero, segundo)
        algoritmo, n, r, p, sal, digest = primero.split("$")
        self.assertEqual(algoritmo, "scrypt")
        self.assertEqual(len(bytes.fromhex(sal)), 16)
        calculado = hashlib.scrypt(clave.encode("utf-8"), salt=bytes.fromhex(sal),
                                   n=int(n), r=int(r), p=int(p), dklen=32).hex()
        self.assertEqual(calculado, digest)

    def test_notificacion_no_expone_datos_ni_credenciales(self):
        salida = io.StringIO()
        with patch.object(negocio, "NOTIFICATION_API_KEY", "TEST_ONLY_SENTINEL"), contextlib.redirect_stdout(salida):
            self.assertTrue(negocio.notificar_cliente("cliente@example.invalid", "Informe reservado"))
        for dato in ("TEST_ONLY_SENTINEL", "cliente@example.invalid", "Informe reservado"):
            self.assertNotIn(dato, salida.getvalue())


class ServicioTests(unittest.TestCase):
    def setUp(self):
        self.client = servicio.app.test_client()

    def test_descripcion_servicio(self):
        respuesta = self.client.get("/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.get_json()["servicio"], "ReportAudit")

    def test_reportes_devuelve_json(self):
        with patch.object(servicio, "buscar_reportes_cliente", return_value=[(3, "o'brien_ltd", 700.0)]) as buscar:
            respuesta = self.client.get("/reportes", query_string={"cliente": "o'brien_ltd"})
        buscar.assert_called_once_with("o'brien_ltd")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.get_json()["total_registros"], 1)
        self.assertEqual(respuesta.get_json()["reportes"][0]["monto"], 700.0)

    def test_conversion_invalida_responde_400_sin_ejecutar(self):
        with patch.object(negocio.subprocess, "run") as ejecutar:
            respuesta = self.client.get("/convertir", query_string={"archivo": "a.html;echo prueba;#"})
        self.assertEqual(respuesta.status_code, 400)
        ejecutar.assert_not_called()

    def test_conversion_valida_responde_con_nombre_pdf(self):
        with patch.object(negocio.subprocess, "run"):
            respuesta = self.client.get("/convertir", query_string={"archivo": "reporte.html"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.get_json(), {"archivo_pdf": "reporte.html.pdf"})


if __name__ == "__main__":
    unittest.main()
