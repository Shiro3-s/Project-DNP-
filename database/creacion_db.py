import sqlite3
import psycopg2
from datetime import datetime
import os
from typing import Optional

class DNPDatabaseCreator:
    """
    Generador de base de datos para el sistema DNP de seguimiento de proyectos
    Soporta SQLite y PostgreSQL
    """
    
    def __init__(self, db_type: str = "sqlite", connection_params: Optional[dict] = None):
        self.db_type = db_type.lower()
        self.connection_params = connection_params or {}
        self.connection = None
        self.cursor = None
        
    def connect(self):
        """Establece conexión con la base de datos"""
        try:
            if self.db_type == "sqlite":
                db_name = self.connection_params.get('database', 'dnp_proyectos.db')
                self.connection = sqlite3.connect(db_name)
                print(f"✅ Conectado a SQLite: {db_name}")
                
            elif self.db_type == "postgresql":
                self.connection = psycopg2.connect(
                    host=self.connection_params.get('host', 'localhost'),
                    database=self.connection_params.get('database', 'dnp_db'),
                    user=self.connection_params.get('user', 'postgres'),
                    password=self.connection_params.get('password', ''),
                    port=self.connection_params.get('port', 5432)
                )
                print(f"✅ Conectado a PostgreSQL")
                
            self.cursor = self.connection.cursor()
            
        except Exception as e:
            print(f"❌ Error conectando a la base de datos: {e}")
            raise
    
    def get_data_types(self):
        """Retorna los tipos de datos según el motor de BD"""
        if self.db_type == "sqlite":
            return {
                'INT': 'INTEGER',
                'VARCHAR': 'TEXT',
                'DATE': 'TEXT',
                'DECIMAL': 'REAL',
                'DOUBLE': 'REAL',
                'BOOLEAN': 'INTEGER'
            }
        else:  # PostgreSQL
            return {
                'INT': 'INTEGER',
                'VARCHAR': 'VARCHAR',
                'DATE': 'DATE',
                'DECIMAL': 'DECIMAL',
                'DOUBLE': 'DOUBLE PRECISION',
                'BOOLEAN': 'BOOLEAN'
            }
    
    def create_tables(self):
        """Crea todas las tablas del sistema DNP"""
        types = self.get_data_types()
        
        # 1. REGION
        create_region = f"""
        CREATE TABLE IF NOT EXISTS Region (
            id_region {types['INT']} PRIMARY KEY,
            nombre_region {types['VARCHAR']}(100) NOT NULL,
            descripcion_region {types['VARCHAR']}(500)
        );
        """
        
        # 2. DEPARTAMENTO
        create_departamento = f"""
        CREATE TABLE IF NOT EXISTS Departamento (
            id_departamento {types['INT']} PRIMARY KEY,
            cod_dane_departamento {types['VARCHAR']}(10) UNIQUE NOT NULL,
            nombre_departamento {types['VARCHAR']}(100) NOT NULL,
            id_region {types['INT']},
            FOREIGN KEY (id_region) REFERENCES Region(id_region)
        );
        """
        
        # 3. SECTOR
        create_sector = f"""
        CREATE TABLE IF NOT EXISTS Sector (
            id_sector {types['INT']} PRIMARY KEY,
            codigo_sector {types['VARCHAR']}(20) UNIQUE NOT NULL,
            nombre_sector {types['VARCHAR']}(200) NOT NULL,
            descripcion_sector {types['VARCHAR']}(500),
            ods_id_ods {types['INT']}
        );
        """
        
        # 4. ODS (Objetivos de Desarrollo Sostenible)
        create_ods = f"""
        CREATE TABLE IF NOT EXISTS Ods (
            id_ods {types['INT']} PRIMARY KEY,
            nombre_ods {types['VARCHAR']}(200) NOT NULL,
            desc_ods {types['VARCHAR']}(500)
        );
        """
        
        # 5. PROGRAMA
        create_programa = f"""
        CREATE TABLE IF NOT EXISTS Programa (
            id_programa {types['INT']} PRIMARY KEY,
            codigo_programa {types['VARCHAR']}(50) UNIQUE NOT NULL,
            nombre_programa {types['VARCHAR']}(300) NOT NULL,
            desc_programa {types['VARCHAR']}(1000),
            objetivo_general {types['VARCHAR']}(1000),
            fecha_inicio_programa {types['DATE']},
            fecha_fin_programa {types['DATE']},
            responsable_programa {types['VARCHAR']}(200)
        );
        """
        
        # 6. TIPO_ESTADO
        create_tipo_estado = f"""
        CREATE TABLE IF NOT EXISTS Tipo_Estado (
            id_tipo_estado {types['INT']} PRIMARY KEY,
            nombre_estado {types['VARCHAR']}(100) NOT NULL,
            desc_estado {types['VARCHAR']}(300)
        );
        """
        
        # 7. ESTADO
        create_estado = f"""
        CREATE TABLE IF NOT EXISTS Estado (
            id_estado {types['INT']} PRIMARY KEY,
            nombre_estado {types['VARCHAR']}(100) NOT NULL,
            desc_estado {types['VARCHAR']}(300),
            Tipo_Estado_id_tipo_estado {types['INT']},
            FOREIGN KEY (Tipo_Estado_id_tipo_estado) REFERENCES Tipo_Estado(id_tipo_estado)
        );
        """
        
        # 8. NIVEL_GOBIERNO
        create_nivel_gobierno = f"""
        CREATE TABLE IF NOT EXISTS Nivel_Gobierno (
            id_nivel_gob {types['INT']} PRIMARY KEY,
            nombre_nivel_gob {types['VARCHAR']}(100) NOT NULL,
            desc_nivel_gob {types['VARCHAR']}(300)
        );
        """
        
        # 9. TIPO_ENTIDAD
        create_tipo_entidad = f"""
        CREATE TABLE IF NOT EXISTS Tipo_Entidad (
            id_tipo_entidad {types['INT']} PRIMARY KEY,
            nombre_tipo_entidad {types['VARCHAR']}(100) NOT NULL,
            desc_tipo_entidad {types['VARCHAR']}(300)
        );
        """
        
        # 10. ENTIDAD_EJECUTORA
        create_entidad_ejecutora = f"""
        CREATE TABLE IF NOT EXISTS Entidad_Ejecutora (
            id_entidad_ejecutora {types['INT']} PRIMARY KEY,
            nombre_entidad {types['VARCHAR']}(300) NOT NULL,
            nit_entidad {types['VARCHAR']}(50),
            email_contacto {types['VARCHAR']}(200),
            telefono_contacto {types['VARCHAR']}(50),
            representante_legal {types['VARCHAR']}(200),
            estado_entidad {types['BOOLEAN']} DEFAULT 1,
            Tipo_Entidad_id_tipo_entidad {types['INT']},
            Nivel_Gobierno_id_nivel_gob {types['INT']},
            FOREIGN KEY (Tipo_Entidad_id_tipo_entidad) REFERENCES Tipo_Entidad(id_tipo_entidad),
            FOREIGN KEY (Nivel_Gobierno_id_nivel_gob) REFERENCES Nivel_Gobierno(id_nivel_gob)
        );
        """
        
        # 11. FUENTE_FINANCIACION
        create_fuente_financiacion = f"""
        CREATE TABLE IF NOT EXISTS Fuente_Financiacion (
            id_fuente {types['INT']} PRIMARY KEY,
            codigo_fuente {types['VARCHAR']}(50) UNIQUE NOT NULL,
            nombre_fuente {types['VARCHAR']}(200) NOT NULL,
            desc_fuente {types['VARCHAR']}(500),
            entidad_financiadora {types['VARCHAR']}(300)
        );
        """
        
        # 12. PROYECTO (Tabla central)
        create_proyecto = f"""
        CREATE TABLE IF NOT EXISTS Proyecto (
            codigo_bpin {types['VARCHAR']}(50) PRIMARY KEY,
            nombre_proyecto {types['VARCHAR']}(500) NOT NULL,
            desc_proyecto {types['VARCHAR']}(2000),
            objetivo_general {types['VARCHAR']}(1000),
            objetivos_especificos {types['VARCHAR']}(2000),
            justificacion {types['VARCHAR']}(2000),
            fecha_inicio_proyecto {types['DATE']},
            fecha_fin_prevista {types['DATE']},
            fecha_fin_registrada {types['DATE']},
            valor_total_proyecto {types['DOUBLE']},
            poblacion_beneficiaria {types['INT']},
            tipo_poblacion_id_tipo_poblacion {types['INT']},
            Sector_id_sector {types['INT']},
            Sector_ods_id_ods {types['INT']},
            Region_id_region {types['INT']},
            Entidad_Ejecutora_id_entidad_ejecutora {types['INT']},
            Entidad_Ejecutora_tipo_entidad_id_tipo_entidad {types['INT']},
            Entidad_Ejecutora_nivel_gobierno_id_nivel_gob {types['INT']},
            Estado_id_estado {types['INT']},
            Estado_tipo_estado_id_tipo_estado {types['INT']},
            Programa_id_programa {types['INT']},
            FOREIGN KEY (Sector_id_sector) REFERENCES Sector(id_sector),
            FOREIGN KEY (Region_id_region) REFERENCES Region(id_region),
            FOREIGN KEY (Entidad_Ejecutora_id_entidad_ejecutora) REFERENCES Entidad_Ejecutora(id_entidad_ejecutora),
            FOREIGN KEY (Estado_id_estado) REFERENCES Estado(id_estado),
            FOREIGN KEY (Programa_id_programa) REFERENCES Programa(id_programa)
        );
        """
        
        # 13. FINANCIACION_PROYECTO
        create_financiacion_proyecto = f"""
        CREATE TABLE IF NOT EXISTS Financiacion_Proyecto (
            id_financiacion {types['INT']} PRIMARY KEY,
            valor_asignado {types['DOUBLE']},
            porcentaje_participacion {types['DECIMAL']}(5,2),
            vigencia_presupuestal {types['DATE']},
            Fuente_Financiacion_id_fuente {types['INT']},
            Proyecto_codigo_bpin {types['VARCHAR']}(50),
            FOREIGN KEY (Fuente_Financiacion_id_fuente) REFERENCES Fuente_Financiacion(id_fuente),
            FOREIGN KEY (Proyecto_codigo_bpin) REFERENCES Proyecto(codigo_bpin)
        );
        """
        
        # 14. AVANCE_FISICO
        create_avance_fisico = f"""
        CREATE TABLE IF NOT EXISTS Avance_Fisico (
            id_avance_fisico {types['INT']} PRIMARY KEY,
            fecha_reporte {types['DATE']} NOT NULL,
            periodo_reporte {types['VARCHAR']}(20),
            porcentaje_avance_acumulado {types['DECIMAL']}(5,2),
            porcentaje_avance_periodo {types['DECIMAL']}(5,2),
            desc_actividades_realizadas {types['VARCHAR']}(2000),
            productos_entregados {types['VARCHAR']}(1000),
            metas_cumplidas {types['INT']},
            dificultades_presentadas {types['VARCHAR']}(1000),
            acciones_correctivas {types['VARCHAR']}(1000),
            responsable_reporte {types['VARCHAR']}(200),
            Proyecto_codigo_bpin {types['VARCHAR']}(50),
            FOREIGN KEY (Proyecto_codigo_bpin) REFERENCES Proyecto(codigo_bpin)
        );
        """
        
        # 15. AVANCE_FINANCIERO
        create_avance_financiero = f"""
        CREATE TABLE IF NOT EXISTS Avance_Financiero (
            id_avance_financiero {types['INT']} PRIMARY KEY,
            fecha_reporte {types['DATE']} NOT NULL,
            periodo_reporte {types['VARCHAR']}(20),
            valor_comprometido {types['DOUBLE']},
            valor_obligado {types['DOUBLE']},
            valor_pagado {types['DOUBLE']},
            porcentaje_ejecucion {types['DECIMAL']}(5,2),
            saldo_disponible {types['DOUBLE']},
            modificaciones_presupuestales {types['DOUBLE']},
            Fuente_Financiacion_id_fuente {types['INT']},
            Proyecto_codigo_bpin {types['VARCHAR']}(50),
            FOREIGN KEY (Fuente_Financiacion_id_fuente) REFERENCES Fuente_Financiacion(id_fuente),
            FOREIGN KEY (Proyecto_codigo_bpin) REFERENCES Proyecto(codigo_bpin)
        );
        """
        
        # Tablas adicionales del modelo completo
        additional_tables = [
            # INDICADOR
            f"""
            CREATE TABLE IF NOT EXISTS Indicador (
                id_indicador {types['INT']} PRIMARY KEY,
                nombre_indicador {types['VARCHAR']}(300) NOT NULL,
                desc_indicador {types['VARCHAR']}(1000),
                tipo_indicador_id_tipo_indicador {types['INT']},
                unidad_medida {types['VARCHAR']}(100)
            );
            """,
            
            # TIPO_INDICADOR
            f"""
            CREATE TABLE IF NOT EXISTS Tipo_Indicador (
                cod_dane_municipio {types['VARCHAR']}(10) PRIMARY KEY,
                nombre_municipio {types['VARCHAR']}(100) NOT NULL,
                coordenadas_mun {types['VARCHAR']}(50),
                Departamento_id_departamento {types['INT']},
                FOREIGN KEY (Departamento_id_departamento) REFERENCES Departamento(id_departamento)
            );
            """,
            
            # SEGUIMIENTO_INDICADOR
            f"""
            CREATE TABLE IF NOT EXISTS Seguimiento_Indicador (
                id_seguimiento {types['INT']} PRIMARY KEY,
                Indicador_id_indicador {types['INT']},
                Indicador_tipo_indicador_id_tipo_indicador {types['INT']},
                fecha_medicion {types['DATE']},
                valor_programado {types['DOUBLE']},
                valor_ejecutado {types['DOUBLE']},
                valor_acumulado {types['DOUBLE']},
                observaciones {types['VARCHAR']}(1000),
                Proyecto_codigo_bpin {types['VARCHAR']}(50),
                FOREIGN KEY (Indicador_id_indicador) REFERENCES Indicador(id_indicador),
                FOREIGN KEY (Proyecto_codigo_bpin) REFERENCES Proyecto(codigo_bpin)
            );
            """
        ]
        
        # Lista de todas las consultas CREATE TABLE
        tables = [
            ("Region", create_region),
            ("Departamento", create_departamento), 
            ("Sector", create_sector),
            ("Ods", create_ods),
            ("Programa", create_programa),
            ("Tipo_Estado", create_tipo_estado),
            ("Estado", create_estado),
            ("Nivel_Gobierno", create_nivel_gobierno),
            ("Tipo_Entidad", create_tipo_entidad),
            ("Entidad_Ejecutora", create_entidad_ejecutora),
            ("Fuente_Financiacion", create_fuente_financiacion),
            ("Proyecto", create_proyecto),
            ("Financiacion_Proyecto", create_financiacion_proyecto),
            ("Avance_Fisico", create_avance_fisico),
            ("Avance_Financiero", create_avance_financiero),
        ]
        
        # Ejecutar creación de tablas
        for table_name, create_sql in tables:
            try:
                self.cursor.execute(create_sql)
                print(f"✅ Tabla {table_name} creada exitosamente")
            except Exception as e:
                print(f"❌ Error creando tabla {table_name}: {e}")
        
        # Crear tablas adicionales
        for i, additional_sql in enumerate(additional_tables, 1):
            try:
                self.cursor.execute(additional_sql)
                print(f"✅ Tabla adicional {i} creada exitosamente")
            except Exception as e:
                print(f"❌ Error creando tabla adicional {i}: {e}")
        
        self.connection.commit()
        print("🎉 ¡Base de datos creada exitosamente!")
    
    def insert_sample_data(self):
        """Inserta datos de prueba en las tablas"""
        print("\n📊 Insertando datos de muestra...")
        
        sample_data = [
            # Regiones
            "INSERT OR IGNORE INTO Region VALUES (1, 'Región Caribe', 'Región norte de Colombia')",
            "INSERT OR IGNORE INTO Region VALUES (2, 'Región Andina', 'Región central montañosa')",
            "INSERT OR IGNORE INTO Region VALUES (3, 'Región Pacífica', 'Región occidental costera')",
            
            # Departamentos
            "INSERT OR IGNORE INTO Departamento VALUES (1, '08', 'Atlántico', 1)",
            "INSERT OR IGNORE INTO Departamento VALUES (2, '11', 'Bogotá D.C.', 2)",
            "INSERT OR IGNORE INTO Departamento VALUES (3, '76', 'Valle del Cauca', 3)",
            
            # Sectores
            "INSERT OR IGNORE INTO Sector VALUES (1, 'EDU', 'Educación', 'Proyectos educativos', 1)",
            "INSERT OR IGNORE INTO Sector VALUES (2, 'SAL', 'Salud', 'Proyectos de salud pública', 2)",
            "INSERT OR IGNORE INTO Sector VALUES (3, 'INF', 'Infraestructura', 'Obras de infraestructura', 3)",
            
            # ODS
            "INSERT OR IGNORE INTO Ods VALUES (1, 'Educación de calidad', 'Garantizar educación inclusiva')",
            "INSERT OR IGNORE INTO Ods VALUES (2, 'Salud y bienestar', 'Garantizar vidas saludables')",
            "INSERT OR IGNORE INTO Ods VALUES (3, 'Infraestructura resiliente', 'Construir infraestructuras resilientes')",
        ]
        
        for sql in sample_data:
            try:
                self.cursor.execute(sql)
            except Exception as e:
                print(f"⚠️ Error insertando dato: {e}")
        
        self.connection.commit()
        print("✅ Datos de muestra insertados")
    
    def create_indexes(self):
        """Crea índices para optimizar consultas"""
        print("\n🚀 Creando índices...")
        
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_proyecto_sector ON Proyecto(Sector_id_sector)",
            "CREATE INDEX IF NOT EXISTS idx_proyecto_region ON Proyecto(Region_id_region)", 
            "CREATE INDEX IF NOT EXISTS idx_proyecto_entidad ON Proyecto(Entidad_Ejecutora_id_entidad_ejecutora)",
            "CREATE INDEX IF NOT EXISTS idx_avance_fisico_fecha ON Avance_Fisico(fecha_reporte)",
            "CREATE INDEX IF NOT EXISTS idx_avance_financiero_fecha ON Avance_Financiero(fecha_reporte)",
        ]
        
        for index_sql in indexes:
            try:
                self.cursor.execute(index_sql)
                print(f"✅ Índice creado")
            except Exception as e:
                print(f"❌ Error creando índice: {e}")
        
        self.connection.commit()
    
    def close(self):
        """Cierra la conexión a la base de datos"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        print("🔐 Conexión cerrada")

def main():
    """Función principal para ejecutar el creador de base de datos"""
    print("🏗️  GENERADOR DE BASE DE DATOS DNP")
    print("=" * 50)
    
    # Configuración para SQLite (por defecto)
    db_creator = DNPDatabaseCreator(
        db_type="sqlite",
        connection_params={'database': 'dnp_seguimiento_proyectos.db'}
    )
    
    # Para PostgreSQL, descomenta y configura:
    # db_creator = DNPDatabaseCreator(
    #     db_type="postgresql",
    #     connection_params={
    #         'host': 'localhost',
    #         'database': 'dnp_db',
    #         'user': 'postgres',
    #         'password': 'tu_password',
    #         'port': 5432
    #     }
    # )
    
    try:
        # Ejecutar proceso completo
        db_creator.connect()
        db_creator.create_tables()
        db_creator.insert_sample_data()
        db_creator.create_indexes()
        
        print("\n🎯 PROCESO COMPLETADO EXITOSAMENTE")
        print("📁 Base de datos creada: dnp_seguimiento_proyectos.db")
        print("📊 Tablas creadas: 15+ tablas principales")
        print("🔍 Índices optimizados creados")
        
    except Exception as e:
        print(f"💥 Error durante la ejecución: {e}")
    finally:
        db_creator.close()

if __name__ == "__main__":
    main()