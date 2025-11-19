

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response



# Endpoint para contacto desde el formulario web
@api_view(['POST'])
@permission_classes([AllowAny])
def contact_email(request):
    nombre = request.data.get('nombre')
    email = request.data.get('email')
    mensaje = request.data.get('mensaje')
    if not (nombre and email and mensaje):
        return Response({'error': 'Faltan campos obligatorios.'}, status=400)
    cuerpo = f"Mensaje de contacto desde la web:\n\nNombre: {nombre}\nEmail: {email}\nMensaje:\n{mensaje}"
    send_mail(
        subject=f"Nuevo mensaje de contacto de {nombre}",
        message=cuerpo,
        from_email=None,  # Usa el default de settings
        recipient_list=['gonzalez.jose2001g@gmail.com'],
        fail_silently=False,
    )
    return Response({'ok': True})
from datetime import datetime

from django.core.cache import cache
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

# Endpoint seguro: solo crea la cita si el código de verificación es válido
@api_view(['POST'])
@permission_classes([AllowAny])
def create_verified_appointment(request):
    """
    Espera en el body: { ...datos de cita..., 'verification_code': 'xxxxxx', 'email': '...' }
    """
    data = request.data.copy()
    code = data.pop('verification_code', None)
    email = data.get('email')
    if not code or not email:
        return Response({'error': 'Se requiere email y código de verificación.'}, status=status.HTTP_400_BAD_REQUEST)
    cache_key = f'verify_code_{email}'
    code_in_cache = cache.get(cache_key)
    if not code_in_cache or str(code).strip() != str(code_in_cache).strip():
        return Response({'error': 'Código de verificación inválido o expirado.'}, status=status.HTTP_400_BAD_REQUEST)
    # Código válido, crear cita
    serializer = DateSerializer(data=data)
    if serializer.is_valid():
        cita = serializer.save()
        # Elimina el código del cache para evitar reuso
        cache.delete(cache_key)
        return Response(DateSerializer(cita).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
from rest_framework import viewsets
from rest_framework.decorators import api_view
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from django.core.mail import send_mail
from django.http import JsonResponse
from django.contrib.auth import authenticate

from rest_framework import viewsets, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .serializer import (
    DateSerializer,
    WorkerSerializer,
    ServiceSerializer,
    WorkerServiceSerializer,
    DayOfWeekSerializer
)
from .models import Date, Worker, Service, WorkerService, DayOfWeek, BlockedSlot
from .utils import get_available_blocks_for_worker, get_admin_blocks_for_worker
import json


# Create your views here.

class DateView(viewsets.ModelViewSet):
    serializer_class = DateSerializer
    queryset = Date.objects.all()
    
class WorkerView(viewsets.ModelViewSet):
    serializer_class = WorkerSerializer
    queryset = Worker.objects.all()

class ServiceView(viewsets.ModelViewSet):
    serializer_class = ServiceSerializer
    queryset = Service.objects.all()

class WorkerServiceView(viewsets.ModelViewSet):
    serializer_class = WorkerServiceSerializer
    queryset = WorkerService.objects.all()

##ENDPOINTS PARA REPORTES    
@api_view(['GET'])
def search_worker_service(request):
    service_id = request.query_params.get('service_id')
    worker_id = request.query_params.get('worker_id')

    if not service_id or not worker_id:
        return Response({'error': 'service_id and worker_id are required'}, status=status.HTTP_400_BAD_REQUEST)

    worker_services = WorkerService.objects.filter(service_id=service_id, worker_id=worker_id)
    serializer = WorkerServiceSerializer(worker_services, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def search_date(request):
    date_id = request.query_params.get('date_id')

    if not date_id:
        return Response({'error': 'date_id is required'}, status=status.HTTP_400_BAD_REQUEST)

    dates = Date.objects.filter(id=date_id)
    serializer = DateSerializer(dates, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def search_worker(request):
    worker_id = request.query_params.get('worker_id')

    if not worker_id:
        return Response({'error': 'worker_id is required'}, status=status.HTTP_400_BAD_REQUEST)

    workers = Worker.objects.filter(id=worker_id)
    serializer = WorkerSerializer(workers, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def search_service(request):
    service_id = request.query_params.get('service_id')

    if not service_id:
        return Response({'error': 'service_id is required'}, status=status.HTTP_400_BAD_REQUEST)

    services = Service.objects.filter(id=service_id)
    serializer = ServiceSerializer(services, many=True)
    return Response(serializer.data)


##ENDPOINTS PARA DETALLES

@api_view(['GET'])
def get_worker_service_details(request):
    workers = Worker.objects.all()
    
    result = []
    for worker in workers:
        worker_services = WorkerService.objects.filter(worker_id=worker).select_related('service_id')
        services = []
        for worker_service in worker_services:
            service = worker_service.service_id
            if service:
                services.append({
                    'service_id': service.service_id,
                    'service_name': service.name
                })
        # Serializar los días disponibles
        available_days = DayOfWeekSerializer(worker.available_days.all(), many=True).data
        result.append({
            'worker_id': worker.worker_id,
            'worker_name': worker.name,
            'worker_birthdate': worker.birthdate,
            'phone': worker.phone,
            'email': worker.email,
            'disponibility': available_days,
            'services': services
        })
    
    return Response(result, status=status.HTTP_200_OK)

@api_view(['GET'])
def getone_date_with_details(request):
    date_id = request.query_params.get('date_id')

    if not date_id:
        return Response({'error': 'date_id is required'}, status=status.HTTP_400_BAD_REQUEST)

    date = get_object_or_404(Date, date_id=date_id)  # Cambiado de id a date_id
    worker_service = date.worker_service_id
    worker = worker_service.worker_id
    service = worker_service.service_id

    result = {
        'date_id': date.date_id,
        'client_name': date.name,
        'dni': date.dni,
        'phone': date.phone,
        'email': date.email,
        'day': date.day,
        'note': date.note,
        'done': date.done,
        'created_at': date.created_at,
        'updated_at': date.updated_at,
        'worker_name': worker.name,
        # 'worker_id': worker.worker_id,
        'service_name': service.name,
        'service_duration': service.duration,
        'start_at': date.start_at,
        'end_at': date.end_at
    }

    return Response(result, status=status.HTTP_200_OK)

@api_view(['GET'])
def get_dates_with_details(request):
    dni = request.query_params.get('dni')
    queryset = Date.objects.select_related('worker_service_id__worker_id', 'worker_service_id__service_id').all().order_by('date_id')
    import logging
    logger = logging.getLogger("django")
    if dni is not None and str(dni).strip() != '':
        dni_str = str(dni).strip()
        logger.warning(f"Filtro DNI recibido: '{dni_str}'")
        try:
            dni_int = int(dni_str)
        except ValueError:
            dni_int = None
        filtered = []
        for date in queryset:
            try:
                date_dni_int = int(date.dni)
            except (ValueError, TypeError):
                continue
            if dni_int is not None and date_dni_int == dni_int:
                worker_service = date.worker_service_id
                worker = worker_service.worker_id
                service = worker_service.service_id
                filtered.append({
                    'date_id': date.date_id,
                    'client_name': date.name,
                    'dni': date.dni,
                    'phone': date.phone,
                    'email': date.email,
                    'day': date.day,
                    'note': date.note,
                    'done': date.done,
                    'created_at': date.created_at,
                    'updated_at': date.updated_at,
                    'start_at': date.start_at,
                    'end_at': date.end_at,
                    'worker_name': worker.name,
                    'service_name': service.name
                })
        logger.warning(f"Queryset tras filter dni numerico: {[d['dni'] for d in filtered]}")
        return Response(filtered, status=status.HTTP_200_OK)

    result = []
    for date in queryset:
        worker_service = date.worker_service_id
        worker = worker_service.worker_id
        service = worker_service.service_id
        result.append({
            'date_id': date.date_id,
            'client_name': date.name,
            'dni': date.dni,
            'phone': date.phone,
            'email': date.email,
            'day': date.day,
            'note': date.note,
            'done': date.done,
            'created_at': date.created_at,
            'updated_at': date.updated_at,
            'start_at': date.start_at,
            'end_at': date.end_at,
            'worker_name': worker.name,
            'service_name': service.name
        })
    return Response(result, status=status.HTTP_200_OK)


##ENDPOINT DE DE CREACION MASIVA

@api_view(['POST'])
def create_services(request):
    serializer = ServiceSerializer(data=request.data, many=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def create_workers(request):
    serializer = WorkerSerializer(data=request.data, many=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def create_worker_services(request):
    serializer = WorkerServiceSerializer(data=request.data, many=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def create_dates(request):
    serializer = DateSerializer(data=request.data, many=True)
    if serializer.is_valid():
        citas = serializer.save()
        # Enviar correo de verificación a cada cita creada
        for cita in citas:
            if cita.email:
                codigo = str(cita.date_id)[:8]  # Código de verificación simple
                subject = 'Verificación de cita en Beauty Roma'
                body = f'Hola {cita.name},\n\nTu cita ha sido registrada exitosamente.\nID de la cita: {cita.date_id}\nCódigo de verificación: {codigo}\nFecha: {cita.day}\nServicio: {cita.service_id.name}\n\nGracias por reservar con nosotros.'
                try:
                    send_mail(subject, body, None, [cita.email], fail_silently=False)
                except Exception as e:
                    print(f'Error enviando correo: {e}')
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


##ENDPOINT DE DISPONIBILIDAD

@api_view(['GET'])
def worker_available_days(request):
    worker_id = request.GET.get('worker_id')
    worker = Worker.objects.get(pk=worker_id)
    available_days = list(worker.available_days.values_list('name', flat=True))
    return Response({"available_days": available_days})

@api_view(['GET'])
def available_blocks_view(request):
    worker_id = request.query_params.get('worker_id')
    day = request.query_params.get('day')
    service_id = request.query_params.get('service_id')
    appointment_id = request.query_params.get('appointment_id')  # Obtener appointment_id


    if not worker_id or not day or not service_id:
        return Response({'error': 'worker_id, day, and service_id are required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        # Agregar logs para verificar los tipos de datos antes de la conversión
        print(f"worker_id (before conversion): {worker_id} (type: {type(worker_id)})")
        print(f"service_id (before conversion): {service_id} (type: {type(service_id)})")

        worker_id = int(worker_id)
        service_id = int(service_id)
        appointment_id = int(appointment_id) if appointment_id else None  # Convertir appointment_id a entero si existe


        print(f"worker_id: {worker_id}, day: {day}, service_id: {service_id}")  # Log de parámetros

        # Agregar logs antes de llamar a la función
        print("Llamando a get_available_blocks_for_worker")
        available_blocks = get_available_blocks_for_worker(worker_id, day, service_id, appointment_id)
        print(f"available_blocks: {available_blocks}")  # Log del resultado

        return Response({'available_blocks': available_blocks}, status=status.HTTP_200_OK)
    except ValueError as ve:
        print(f"ValueError: {str(ve)}")  # Log de excepción ValueError
        return Response({'error': 'worker_id and service_id must be integers'}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        print(f"Error: {str(e)}")  # Log de excepción general
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    
##ENDPOINT DE CREACION PERSONALIZADA

from rest_framework import viewsets
from rest_framework.decorators import api_view
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
import json
from django.http import JsonResponse
from rest_framework.response import Response
from rest_framework import status
from .serializer import DateSerializer, WorkerSerializer, ServiceSerializer, WorkerServiceSerializer, DayOfWeekSerializer
from .models import Date, Worker, Service, WorkerService, DayOfWeek
from .utils import get_available_blocks_for_worker
from django.core.mail import send_mail



# Create your views here.

class DateView(viewsets.ModelViewSet):
    serializer_class = DateSerializer
    queryset = Date.objects.all()
    
class WorkerView(viewsets.ModelViewSet):
    serializer_class = WorkerSerializer
    queryset = Worker.objects.all()

class ServiceView(viewsets.ModelViewSet):
    serializer_class = ServiceSerializer
    queryset = Service.objects.all()

class WorkerServiceView(viewsets.ModelViewSet):
    serializer_class = WorkerServiceSerializer
    queryset = WorkerService.objects.all()

##ENDPOINTS PARA REPORTES    
@api_view(['GET'])
def search_worker_service(request):
    service_id = request.query_params.get('service_id')
    worker_id = request.query_params.get('worker_id')

    if not service_id or not worker_id:
        return Response({'error': 'service_id and worker_id are required'}, status=status.HTTP_400_BAD_REQUEST)

    worker_services = WorkerService.objects.filter(service_id=service_id, worker_id=worker_id)
    serializer = WorkerServiceSerializer(worker_services, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def search_date(request):
    date_id = request.query_params.get('date_id')

    if not date_id:
        return Response({'error': 'date_id is required'}, status=status.HTTP_400_BAD_REQUEST)

    dates = Date.objects.filter(id=date_id)
    serializer = DateSerializer(dates, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def search_worker(request):
    worker_id = request.query_params.get('worker_id')

    if not worker_id:
        return Response({'error': 'worker_id is required'}, status=status.HTTP_400_BAD_REQUEST)

    workers = Worker.objects.filter(id=worker_id)
    serializer = WorkerSerializer(workers, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def search_service(request):
    service_id = request.query_params.get('service_id')

    if not service_id:
        return Response({'error': 'service_id is required'}, status=status.HTTP_400_BAD_REQUEST)

    services = Service.objects.filter(id=service_id)
    serializer = ServiceSerializer(services, many=True)
    return Response(serializer.data)


##ENDPOINTS PARA DETALLES

@api_view(['GET'])
def get_worker_service_details(request):
    workers = Worker.objects.all()
    
    result = []
    for worker in workers:
        worker_services = WorkerService.objects.filter(worker_id=worker).select_related('service_id')
        services = []
        for worker_service in worker_services:
            service = worker_service.service_id
            if service:
                services.append({
                    'service_id': service.service_id,
                    'service_name': service.name
                })
        # Serializar los días disponibles
        available_days = DayOfWeekSerializer(worker.available_days.all(), many=True).data
        result.append({
            'worker_id': worker.worker_id,
            'worker_name': worker.name,
            'worker_birthdate': worker.birthdate,
            'phone': worker.phone,
            'email': worker.email,
            'disponibility': available_days,
            'services': services
        })
    
    return Response(result, status=status.HTTP_200_OK)

@api_view(['GET'])
def getone_date_with_details(request):
    date_id = request.query_params.get('date_id')

    if not date_id:
        return Response({'error': 'date_id is required'}, status=status.HTTP_400_BAD_REQUEST)

    date = get_object_or_404(Date, date_id=date_id)  # Cambiado de id a date_id
    worker_service = date.worker_service_id
    worker = worker_service.worker_id
    service = worker_service.service_id

    result = {
        'date_id': date.date_id,
        'client_name': date.name,
        'dni': date.dni,
        'phone': date.phone,
        'email': date.email,
        'day': date.day,
        'note': date.note,
        'done': date.done,
        'created_at': date.created_at,
        'updated_at': date.updated_at,
        'worker_name': worker.name,
        # 'worker_id': worker.worker_id,
        'service_name': service.name,
        'service_duration': service.duration,
        'start_at': date.start_at,
        'end_at': date.end_at
    }

    return Response(result, status=status.HTTP_200_OK)

@api_view(['GET'])
def get_dates_with_details(request):
    dates = Date.objects.select_related('worker_service_id__worker_id', 'worker_service_id__service_id').all().order_by('date_id')
    
    result = []
    for date in dates:
        worker_service = date.worker_service_id
        worker = worker_service.worker_id
        service = worker_service.service_id
        result.append({
            'date_id': date.date_id,
            'client_name': date.name,
            'dni': date.dni,
            'phone': date.phone,
            'email': date.email,
            'day': date.day,
            'note': date.note,
            'done': date.done,
            'created_at': date.created_at,
            'updated_at': date.updated_at,
            'start_at': date.start_at,
            'end_at': date.end_at,
            'worker_name': worker.name,
            'service_name': service.name
        })
    
    return Response(result, status=status.HTTP_200_OK)


##ENDPOINT DE DE CREACION MASIVA

@api_view(['POST'])
def create_services(request):
    serializer = ServiceSerializer(data=request.data, many=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def create_workers(request):
    serializer = WorkerSerializer(data=request.data, many=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def create_worker_services(request):
    serializer = WorkerServiceSerializer(data=request.data, many=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def create_dates(request):
    serializer = DateSerializer(data=request.data, many=True)
    if serializer.is_valid():
        citas = serializer.save()
        # Enviar correo de verificación a cada cita creada
        for cita in citas:
            if cita.email:
                codigo = str(cita.date_id)[:8]  # Código de verificación simple
                subject = 'Verificación de cita en Beauty Roma'
                body = f'Hola {cita.name},\n\nTu cita ha sido registrada exitosamente.\nCódigo de verificación: {codigo}\nFecha: {cita.day}\nServicio: {cita.service_id.name}\n\nGracias por reservar con nosotros.'
                try:
                    send_mail(subject, body, None, [cita.email], fail_silently=False)
                except Exception as e:
                    print(f'Error enviando correo: {e}')
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



##ENDPOINT DE CREACION PERSONALIZADA

@csrf_exempt
def create_worker(request):
    if request.method == 'POST':
        try:
            body_unicode = request.body.decode('utf-8')
            body_data = json.loads(body_unicode)
            
            print("📦 Body recibido:", body_data)

            name = body_data.get('name')
            phone = body_data.get('phone')
            email = body_data.get('email')
            birthdate = body_data.get('birthdate', None)
            available_days = body_data.get('available_days', [])

            # Traducción de español a inglés para los días
            day_translation = {
                "Lunes": "Monday",
                "Martes": "Tuesday",
                "Miercoles": "Wednesday",
                "Jueves": "Thursday",
                "Viernes": "Friday",
                "Sabado": "Saturday",
                "Domingo": "Sunday"
            }
            translated_days = [day_translation.get(day, day) for day in available_days]

            # Crear y guardar el worker
            worker = Worker(
                name=name,
                phone=phone,
                email=email,
                birthdate=birthdate
            )
            worker.save()

            if translated_days:
                day_objs = DayOfWeek.objects.filter(name__in=translated_days)
                if not day_objs.exists():
                    raise ValueError(f"No se encontraron días válidos: {translated_days}")
                worker.available_days.set(day_objs)

            print(f"✅ Worker creado: {worker.name} con días: {translated_days}")
            return JsonResponse({
                'message': 'Worker created successfully',
                'worker_id': worker.worker_id
            }, status=201)

        except Exception as e:
            print(f"❌ Error al crear trabajador: {e}")
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request method'}, status=400)


@csrf_exempt
def edit_worker(request, worker_id):
    if request.method in ['PUT', 'PATCH']:
        body_unicode = request.body.decode('utf-8')
        body_data = json.loads(body_unicode)
        
        worker = get_object_or_404(Worker, pk=worker_id)
        
        name = body_data.get('name', worker.name)
        phone = body_data.get('phone', worker.phone)
        email = body_data.get('email', worker.email)
        available_days = body_data.get('available_days', None)  # Lista o None
        birthdate = body_data.get('birthdate', worker.birthdate)

        worker.name = name
        worker.phone = phone
        worker.email = email
        worker.birthdate = birthdate
        worker.save()
        # Actualizar días disponibles si se envían
        if available_days is not None:
            if isinstance(available_days, list) and available_days and isinstance(available_days[0], dict):
                available_days = [d.get('name') for d in available_days if d.get('name')]

            es_to_en = {
                "Lunes": "Monday",
                "Martes": "Tuesday",
                "Miercoles": "Wednesday",
                "Jueves": "Thursday",
                "Viernes": "Friday",
                "Sabado": "Saturday",
                "Domingo": "Sunday",
            }
            translated = [es_to_en.get(d, d) for d in (available_days or [])]

            day_objs = DayOfWeek.objects.filter(name__in=translated)
            worker.available_days.set(day_objs)  # ← persiste correctamente

        print(f"Updating Worker: {worker.name}, Available Days: {available_days}")
        
        return JsonResponse({
            'message': 'Worker updated successfully',
            'data': body_data,
            'worker_id': worker.worker_id
        }, status=200)
    return JsonResponse({'error': 'Invalid request method'}, status=400)



# Enviar código de verificación al email
@csrf_exempt
def send_verification_code_email(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            to_email = data.get('to')
            code = data.get('code')
            if not to_email or not code:
                return JsonResponse({'error': 'Faltan parámetros'}, status=400)
            subject = 'Código de verificación para agendar cita'
            body = f'Tu código de verificación es: {code}'
            send_mail(
                subject,
                body,
                'your-email@example.com',
                [to_email],
                fail_silently=False,
            )
            return JsonResponse({'message': 'Código enviado exitosamente'}, status=200)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Método no permitido'}, status=405)

# Enviar correo de confirmación de cita (solo tras validación)
@csrf_exempt
def send_email(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            to_email = data.get('to')
            subject = data.get('subject')
            body = data.get('body')
            if not to_email or not subject or not body:
                return JsonResponse({'error': 'Faltan parámetros'}, status=400)

            send_mail(
                subject,
                '',  # Mensaje de texto plano opcional
                'your-email@example.com',  # From email
                [to_email],
                fail_silently=False,
                html_message=body  # Enviar el HTML correctamente
            )

            return JsonResponse({'message': 'Correo enviado exitosamente'}, status=200)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Método no permitido'}, status=405)

@api_view(['GET'])
def list_days(request):
    days = DayOfWeek.objects.all().values('id', 'name')
    return Response(list(days))


##ENDPOINT DE DISPONIBILIDAD

@api_view(['GET'])
def available_blocks_view(request):
    """
    Devuelve bloques disponibles para citas (excluyendo citas y bloqueos)
    """
    worker_id = request.query_params.get('worker_id')
    day = request.query_params.get('day')
    service_id = request.query_params.get('service_id')
    appointment_id = request.query_params.get('appointment_id')

    if not worker_id or not day or not service_id:
        return Response({'error': 'worker_id, day, and service_id are required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        worker_id = int(worker_id)
        service_id = int(service_id)
        appointment_id = int(appointment_id) if appointment_id else None

        available_blocks = get_available_blocks_for_worker(worker_id, day, service_id, appointment_id)
        return Response({'available_blocks': available_blocks}, status=status.HTTP_200_OK)

    except ValueError:
        return Response({'error': 'worker_id, service_id, and appointment_id must be integers'}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        print(f"Error en available_blocks_view: {str(e)}")
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def marked_days(request):
    """
    Devuelve los días que tienen al menos un bloqueo entre las fechas dadas
    """
    try:
        worker_id = int(request.GET.get("worker_id"))
        start_date_str = request.GET.get("start_date")
        end_date_str = request.GET.get("end_date")

        if not worker_id or not start_date_str or not end_date_str:
            return Response({"error": "worker_id, start_date y end_date son requeridos"}, status=400)

        # Convertir strings a date
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()

        # Días con bloqueos
        blocked_days = set(BlockedSlot.objects.filter(
            worker_id=worker_id,
            day__range=[start_date, end_date]
        ).values_list('day', flat=True).distinct())

        # Preparar respuesta
        result = [{"date": day.strftime('%Y-%m-%d')} for day in blocked_days]

        return Response({"marked_days": result})
    except Exception as e:
        print(f"Error en marked_days: {str(e)}")
        return Response({"error": str(e)}, status=500)



@csrf_exempt
def send_email(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            to_email = data.get('to')
            subject = data.get('subject')
            body = data.get('body')

            send_mail(
                subject,
                body,
                'your-email@example.com',  # From email
                [to_email],
                fail_silently=False,
            )

            return JsonResponse({'message': 'Correo enviado exitosamente'}, status=200)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Método no permitido'}, status=405)

@csrf_exempt
@api_view(['POST'])
def toggle_block(request):
    """
    Crea o elimina un bloqueo (validando que no se solape con citas)
    """
    try:
        data = request.data
        worker_id = data.get("worker_id")
        day = data.get("day")
        start = data.get("start")
        end = data.get("end")
        state = data.get("state")  # "bloqueado" o "disponible"

        if not all([worker_id, day, start, end, state]):
            return Response({"error": "Parámetros requeridos: worker_id, day, start, end, state"}, status=400)

        # Validar solapamiento con citas
        overlapping_appointments = Date.objects.filter(
            worker_service_id__worker_id=worker_id,
            day=day,
            start_at__lt=end,
            end_at__gt=start
        ).exists()

        if state == "bloqueado":
            if overlapping_appointments:
                return Response({"error": "No se puede bloquear este horario, ya existe una cita en ese rango."}, status=400)

            BlockedSlot.objects.get_or_create(
                worker_id=worker_id,
                day=day,
                start_time=start,
                end_time=end
            )
            return Response({"message": "Bloqueo creado correctamente"}, status=201)
        else:
            BlockedSlot.objects.filter(
                worker_id=worker_id,
                day=day,
                start_time=start,
                end_time=end
            ).delete()
            return Response({"message": "Bloqueo eliminado correctamente"}, status=200)

    except Exception as e:
        print(f"Error en toggle_block: {e}")
        return Response({"error": str(e)}, status=500)




@api_view(['GET'])
def day_blocks(request):
    """
    Devuelve todos los bloques bloqueados para un trabajador en un día específico.
    """
    try:
        worker_id = int(request.GET.get("worker_id"))
        day_str = request.GET.get("day")

        if not worker_id or not day_str:
            return Response({"error": "worker_id y day son requeridos"}, status=400)

        # Convertir a fecha para asegurar que el formato es válido
        day = datetime.strptime(day_str, "%Y-%m-%d").date()

        blocked_slots = BlockedSlot.objects.filter(worker_id=worker_id, day=day)
        blocks = [
            {
                "start": slot.start_time.strftime('%H:%M'),
                "end": slot.end_time.strftime('%H:%M'),
                "status": "blocked"
            }
            for slot in blocked_slots
        ]
        return Response({"blocks": blocks}, status=200)
    except Exception as e:
        print(f"Error en day_blocks: {e}")
        return Response({"error": str(e)}, status=500)

@api_view(['POST'])
def admin_login(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(username=username, password=password)  # Busca el usuario en la base de datos
    if user and user.is_staff:  # Verifica si el usuario tiene permisos de administrador
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })
    return Response({'error': 'Credenciales inválidas'}, status=400)