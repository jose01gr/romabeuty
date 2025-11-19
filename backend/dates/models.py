from django.db import models
from multiselectfield import MultiSelectField
import uuid
from django.utils import timezone


# Create your models here.

class Service(models.Model):
    DURATION_CHOICES = [
        ('30', '30 min'),
        ('60', '60 min'),
        ('90', '90 min'),
        ('120', '120 min'),
    ]
    
    service_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True, default='Descripcion del servicio')
    category = models.CharField(max_length=255, default='Belleza')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=75.00)
    duration = models.CharField(max_length=20, choices=DURATION_CHOICES, default='60 min')
    status = models.BooleanField(default=True)
    def __str__(self):
        return f"{self.name}"
    
class DayOfWeek(models.Model):
    DAY_CHOICES = [
        ('Monday', 'Lunes'),
        ('Tuesday', 'Martes'),
        ('Wednesday', 'Miercoles'),
        ('Thursday', 'Jueves'),
        ('Friday', 'Viernes'),
        ('Saturday', 'Sabado'),
        ('Sunday', 'Domingo'),
    ]
    name = models.CharField(max_length=10, choices=DAY_CHOICES, unique=True)

    def __str__(self):
        return dict(self.DAY_CHOICES).get(self.name, self.name)
    
class Worker(models.Model):
    worker_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    birthdate = models.DateField(blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    available_days = models.ManyToManyField('DayOfWeek', blank=True, help_text="Select available days")

    def __str__(self):
        return f"{self.name}"

    
class WorkerService(models.Model):
    worker_service_id = models.AutoField(primary_key=True)
    worker_id = models.ForeignKey('Worker', on_delete=models.CASCADE)
    service_id = models.ForeignKey('Service', on_delete=models.CASCADE)
    def __str__(self):
        return f"{self.worker_id} - {self.service_id}"


class Date(models.Model):
    DONE_CHOICES = [
        ('N', 'No'),
        ('Y', 'Yes'),
        ('C', 'Canceled'),
    ]
    # date_id será un CharField generado como dni+fecha+hora solo números
    date_id = models.CharField(primary_key=True, max_length=32, editable=False, unique=True)
    name = models.CharField(max_length=255, default='Anonim')
    dni = models.CharField(default='1234567890',max_length=12)
    phone = models.CharField(null=True, blank=True, max_length=20)
    email = models.EmailField(null=True, blank=True)
    day = models.DateField()
    note = models.TextField(blank=True)
    done = models.CharField(max_length=1, choices=DONE_CHOICES, default='N')
    service_id = models.ForeignKey('Service', on_delete=models.CASCADE, null=False)
    worker_service_id = models.ForeignKey('WorkerService', on_delete=models.CASCADE, default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    start_at = models.TimeField(null=True, blank=True)
    end_at = models.TimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"{self.date_id} - {self.day} - {self.done}"

    def save(self, *args, **kwargs):
        # Si no tiene date_id, lo generamos como dni+YYYYMMDD+HHMM
        if not self.date_id:
            dni = str(self.dni)
            fecha = self.day.strftime('%Y%m%d') if self.day else ''
            hora = self.start_at.strftime('%H%M') if self.start_at else ''
            self.date_id = f"{dni}{fecha}{hora}"

        # Verificar si la cita está siendo cancelada
        liberar_bloque = False
        if self.pk:
            # Si ya existe en la base de datos, comparar el estado anterior
            try:
                prev = Date.objects.get(pk=self.pk)
                if prev.done != 'C' and self.done == 'C':
                    liberar_bloque = True
            except Date.DoesNotExist:
                pass
        else:
            if self.done == 'C':
                liberar_bloque = True

        super().save(*args, **kwargs)

        # Si se debe liberar el bloque, eliminar el BlockedSlot correspondiente
        if liberar_bloque and self.start_at and self.end_at:
            from .models import BlockedSlot, WorkerService
            # Obtener el trabajador real desde WorkerService
            worker = self.worker_service_id.worker_id if self.worker_service_id else None
            if worker:
                BlockedSlot.objects.filter(
                    worker=worker,
                    day=self.day,
                    start_time=self.start_at,
                    end_time=self.end_at
                ).delete()


class BlockedSlot(models.Model):
    worker = models.ForeignKey(Worker, on_delete=models.CASCADE)
    day = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        unique_together = ('worker', 'day', 'start_time', 'end_time')

    def __str__(self):
        return f"{self.worker.name} - {self.day} {self.start_time} to {self.end_time}"