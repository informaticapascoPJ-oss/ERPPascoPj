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
