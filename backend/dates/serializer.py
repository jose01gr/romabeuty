from rest_framework import serializers
from .models import Date, Worker, Service, WorkerService, DayOfWeek

class DayOfWeekSerializer(serializers.ModelSerializer):
    class Meta:
        model = DayOfWeek
        fields = ['id', 'name']

class DateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Date
        fields = '__all__'
        read_only_fields = ['date_id']
        #fields ('date_id', 'name', 'dni', 'phone', 'email', 'day', 'time', 'note', 'done', 'service_id', 'worker_service_id', 'created_at', 'updated_at')

class WorkerSerializer(serializers.ModelSerializer):
    available_days = DayOfWeekSerializer(many=True, read_only=True)
    # Si prefieres solo los nombres, usa:
    # available_days = serializers.SlugRelatedField(many=True, read_only=True, slug_field='name')

    class Meta:
        model = Worker
        fields = '__all__'

class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = '__all__'

class WorkerServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkerService
        fields = '__all__'
