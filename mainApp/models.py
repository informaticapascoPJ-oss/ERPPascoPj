from django.db import models

class SedeJudicial(models.Model):
    f_nombre = models.CharField("Nombre de la sede judicial", max_length=100)

    class Meta:
        db_table = "t_sede_judicial"  # Nombre exacto de la tabla en PostgreSQL
        verbose_name = "Sede Judicial"
        verbose_name_plural = "Sedes Judiciales"

    def __str__(self):
        return self.f_nombre


class Oficina(models.Model):
    f_sede = models.ForeignKey(
        SedeJudicial,
        on_delete=models.CASCADE,
        related_name="r_oficinas",  # nombre de la relación inversa
        db_column="f_sede_id",       # nombre exacto de la columna en PostgreSQL
        verbose_name="Sede Judicial"
    )
    f_nombre = models.CharField("Nombre de la oficina", max_length=100)

    class Meta:
        db_table = "t_oficina"
        verbose_name = "Oficina"
        verbose_name_plural = "Oficinas"

    def __str__(self):
        return f"{self.f_nombre} ({self.f_sede.f_nombre})"

# Tabla de Usuarios

class t_Usuario(models.Model):
    # Campo con nombre personalizado para la columna de la base de datos
    f_dni = models.CharField(
        max_length=20, 
        unique=True, 
        verbose_name="DNI / Documento" # Nombre legible en el panel de administración
    ) 
    f_nombre = models.CharField(
        max_length=100,
        verbose_name="Nombre(s)"
    )
    f_apellido_paterno = models.CharField(
        max_length=100,
        verbose_name="Apellido Paterno"
    )
    f_apellido_materno = models.CharField(
        max_length=100,
        verbose_name="Apellido Materno"
    )
    
    # Campo para auditoría (se establece automáticamente al crear el registro)
    f_fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de Creación"
    )

    def __str__(self):
        return f"{self.f_apellido_paterno} {self.f_apellido_materno}, {self.f_nombre} (DNI: {self.f_dni})"

    class Meta:
        # Esto le dice a Django cómo llamar a la tabla en la base de datos.
        # Si no lo defines, Django usaría el nombre por defecto: visitas_t_usuario.
        # Al definirlo, se asegura que el nombre de la tabla sea 't_usuario'
        db_table = 't_usuario'
        
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

class t_Visita(models.Model):
    f_usuario = models.ForeignKey(
        't_Usuario',  # Persona que visita
        on_delete=models.PROTECT,
        verbose_name="Usuario / Visitante",
        db_column="f_usuario_id"
    )
    f_oficina_destino = models.ForeignKey(
        'Oficina',  # Oficina de destino
        on_delete=models.PROTECT,
        verbose_name="Oficina de Destino",
        db_column="f_oficina_destino_id"
    )
    f_entrada = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="Fecha y Hora de Entrada"
    )
    f_salida = models.DateTimeField(
        null=True, blank=True, 
        verbose_name="Fecha y Hora de Salida"
    )

    class Meta:
        db_table = 't_visita'
        verbose_name = "Registro de Visita"
        verbose_name_plural = "Registros de Visitas"

    def __str__(self):
        return f"Visita de {self.f_usuario.f_nombre} a {self.f_oficina_destino.f_nombre}"