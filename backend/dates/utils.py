# backend/dates/utils.py

from datetime import datetime, timedelta
from .models import Date, BlockedSlot, WorkerService

def calculate_available_blocks(service_duration, work_hours=9, break_duration=30):
    blocks = []
    start_time = datetime.strptime("09:00", "%H:%M")
    lunch_start = datetime.strptime("12:00", "%H:%M")
    lunch_end = datetime.strptime("13:00", "%H:%M")
    end_time = start_time + timedelta(hours=work_hours + 1)  
    current_time = start_time

    while current_time + timedelta(minutes=service_duration) <= end_time:
        next_time = current_time + timedelta(minutes=service_duration)
        # Excluir el bloque de almuerzo
        if current_time < lunch_start and next_time <= lunch_start:
            blocks.append((current_time.time(), next_time.time()))
        elif current_time >= lunch_end:
            blocks.append((current_time.time(), next_time.time()))
        current_time = next_time + timedelta(minutes=break_duration) 

        if current_time >= lunch_start and current_time < lunch_end:
            current_time = lunch_end

    return blocks

def blocks_overlap(start1, end1, start2, end2):
    return start1 < end2 and start2 < end1


def get_available_blocks_for_worker(worker_id, day, service_id, appointment_id=None):
    """
    Devuelve bloques disponibles para CLIENTES (excluyendo citas y bloqueos del admin)
    """
    from .models import Date, Worker, Service, BlockedSlot

    worker = Worker.objects.get(pk=worker_id)
    day_name = datetime.strptime(day, '%Y-%m-%d').strftime('%A')
    available_day_names = worker.available_days.values_list('name', flat=True)

    if day_name not in available_day_names:
        return []

    service = Service.objects.get(pk=service_id)

    try:
        service_duration = int(service.duration)
    except ValueError:
        raise ValueError("Service duration must be an integer")

    all_blocks = calculate_available_blocks(service_duration)

    # Citas existentes
    existing_appointments = Date.objects.filter(
        worker_service_id__worker_id=worker_id,
        day=day
    ).exclude(done='C')
    if appointment_id:
        existing_appointments = existing_appointments.exclude(pk=appointment_id)
    booked_blocks = [(appointment.start_at, appointment.end_at) for appointment in existing_appointments]

    # Bloqueos del admin
    # Asegurarse de filtrar por el campo correcto (worker como objeto)
    from .models import Worker
    worker_obj = Worker.objects.get(pk=worker_id)
    blocked_slots = BlockedSlot.objects.filter(worker=worker_obj, day=day)
    blocked_blocks = [(slot.start_time, slot.end_time) for slot in blocked_slots]

    # Unir todo lo ocupado
    occupied_blocks = booked_blocks + blocked_blocks

    # Filtrar bloques disponibles
    available_blocks = [
    block for block in all_blocks
    if not any(
        blocks_overlap(block[0], block[1], occupied_start, occupied_end)
        for occupied_start, occupied_end in occupied_blocks
    )
]

    return available_blocks


def get_admin_blocks_for_worker(worker_id, day, service_id):
    """
    Genera TODOS los bloques para el trabajador (aunque estén ocupados o bloqueados).
    Los marca como 'booked', 'blocked' o 'available'.
    """
    try:
        worker_service = WorkerService.objects.get(worker_id=worker_id, service_id=service_id)
    except WorkerService.DoesNotExist:
        return [], []

    # Suponiendo que tienes campos start_time y end_time en WorkerService o Worker
    # Si no, pon los valores por defecto aquí
    start_time = getattr(worker_service, 'start_time', None)
    end_time = getattr(worker_service, 'end_time', None)
    duration = int(worker_service.service_id.duration)

    # Si no tienes start_time/end_time en WorkerService, usa valores por defecto:
    if not start_time:
        start_time = datetime.strptime("09:00", "%H:%M").time()
    if not end_time:
        end_time = datetime.strptime("18:00", "%H:%M").time()

    work_day = datetime.strptime(day, "%Y-%m-%d").date()

    # Generar bloques
    blocks = []
    current = datetime.combine(work_day, start_time)
    end_datetime = datetime.combine(work_day, end_time)

    while current + timedelta(minutes=duration) <= end_datetime:
        blocks.append((current.time(), (current + timedelta(minutes=duration)).time()))
        current += timedelta(minutes=duration)

    # Obtener reservas y bloqueos
    booked_slots = Date.objects.filter(
        worker_service_id__worker_id=worker_id,
        day=work_day
    ).values_list('start_at', 'end_at')
    booked_set = {(b[0].strftime('%H:%M'), b[1].strftime('%H:%M')) for b in booked_slots}

    blocked_slots = BlockedSlot.objects.filter(worker_id=worker_id, day=work_day)
    blocked_set = {(b.start_time.strftime('%H:%M'), b.end_time.strftime('%H:%M')) for b in blocked_slots}

    # Armar respuesta con estados
    result = []
    for start, end in blocks:
        start_str, end_str = start.strftime('%H:%M'), end.strftime('%H:%M')
        if (start_str, end_str) in booked_set:
            status = "booked"
        elif (start_str, end_str) in blocked_set:
            status = "blocked"
        else:
            status = "available"
        result.append({
            "start": start_str,
            "end": end_str,
            "status": status
        })

    return result, []
