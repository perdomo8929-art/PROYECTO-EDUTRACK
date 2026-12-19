"""Gestor centralizado de credenciales y conexiones SSL con MySQL en Aiven."""

 

import os

import pymysql

from exceptions.custom_exceptions import DatabaseConnectionError

 

# CREDENCIALES DE PRACTICA EDUCATIVA (reemplaza por los datos reales de Aiven)

MYSQL_HOST = "mysql-tu-instancia.aivencloud.com"

MYSQL_PORT = 12345

MYSQL_USER = "avnadmin"

MYSQL_PASSWORD = "tu_contrasena_de_aiven"

MYSQL_DB = "defaultdb"

SECRET_KEY = "edutrack-clave-practica-2026"

 

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CERT_PATH = os.path.join(BASE_DIR, "aiven-ca.pem")

 

 

class DatabaseConfig:

    """Administra los parametros y la apertura de conexiones seguras a MySQL."""

 

    @staticmethod

    def get_connection():

        """Crea y retorna una conexion activa cifrada mediante certificado SSL."""

        host = str(MYSQL_HOST).strip()

        user = str(MYSQL_USER).strip()

        password = str(MYSQL_PASSWORD).strip()

        database = str(MYSQL_DB).strip() or "defaultdb"

        port_raw = str(MYSQL_PORT).strip()

 

        if not all([host, user, password]):

            raise DatabaseConnectionError(

                "Faltan credenciales en config/database.py: "

                "MYSQL_HOST, MYSQL_USER o MYSQL_PASSWORD."

            )

 

        if "tu-instancia" in host or "tu_contrasena" in password:

            raise DatabaseConnectionError(

                "Reemplaza los valores de ejemplo en config/database.py "

                "por tus datos reales de Aiven."

            )

 

        if not (port_raw.isascii() and port_raw.isdigit()):

            raise DatabaseConnectionError(

                f"El puerto MYSQL_PORT '{port_raw}' debe ser un numero entero valido."

           )

 

        port = int(port_raw)

        if not (1 <= port <= 65535):

            raise DatabaseConnectionError(

                f"El puerto MYSQL_PORT '{port}' esta fuera del rango valido (1-65535)."

            )

 

        if not os.path.exists(CERT_PATH):

            raise DatabaseConnectionError(

                f"No se encontro el certificado SSL 'aiven-ca.pem' en: {CERT_PATH}"

            )

 

        try:

            return pymysql.connect(

                host=host,

                port=port,

                user=user,

                password=password,

                database=database,

                ssl={"ca": CERT_PATH},

               cursorclass=pymysql.cursors.DictCursor,

                charset="utf8mb4",

                connect_timeout=10,

            )

        except pymysql.MySQLError as error:

            raise DatabaseConnectionError(

                f"No fue posible conectar con MySQL en Aiven: {error}"

            ) from error
