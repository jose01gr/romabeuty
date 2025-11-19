from django.contrib import admin
from .models import Date, Service, Worker, WorkerService, DayOfWeek
# Register your models here.
admin.site.register(Date)
admin.site.register(Service)
admin.site.register(Worker)
admin.site.register(WorkerService)
admin.site.register(DayOfWeek)