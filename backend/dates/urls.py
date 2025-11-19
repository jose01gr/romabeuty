from django.urls import path, include
from rest_framework.documentation import include_docs_urls
from rest_framework.routers import DefaultRouter
from dates import views
from dates.views_email import SendVerificationEmailView
from dates.views_verification import SendVerificationCodeView, ConfirmVerificationCodeView

router = DefaultRouter()
router.register(r'dates', views.DateView, 'dates')
router.register(r'workers', views.WorkerView, 'workers')
router.register(r'services', views.ServiceView, 'services')
router.register(r'workerservices', views.WorkerServiceView, 'workerservices')

# Gemini proxy endpoint
from dates.views_gemini import gemini_proxy

urlpatterns = [
    path('api/v1/gemini_proxy/', gemini_proxy, name='gemini_proxy'),
    path("api/v1/", include(router.urls)),
    path("docs/", include_docs_urls(title="Beauty API")),


    #Endpoints de reportes
    path("api/v1/reports/search_worker_service/", views.search_worker_service, name='search_worker_service'),
    path("api/v1/reports/search_date/", views.search_date, name='search_date'),
    path("api/v1/reports/search_worker/", views.search_worker, name='search_worker'),
    path("api/v1/reports/search_service/", views.search_service, name='search_service'),
    
    #DetailEndpoints
    path("api/v1/details/get_worker_service_details/", views.get_worker_service_details, name='get_worker_service_details'),
    path("api/v1/details/get_dates_with_details/", views.get_dates_with_details, name='get_dates_with_details'),
    path("api/v1/details/getone_date_with_details/", views.getone_date_with_details, name='getone_date_with_details'),

    
    #Endpoints de creacion masivas (QA)
    path('api/v1/massive/create_services/', views.create_services, name='create_services'),
    path('api/v1/massive/create_workers/', views.create_workers, name='create_workers'),
    path('api/v1/massive/create_worker_services/', views.create_worker_services, name='create_worker_services'),    
    path('api/v1/massive/create_dates/', views.create_dates, name='create_dates'),
    
    #Endpoints de disponibilidad
    path('api/v1/available_blocks/', views.available_blocks_view, name='available_blocks'),

    path('api/v1/contact_email/', views.contact_email, name='contact_email'),


    # NUEVOS: Calendario Admin / Cliente y toggle de bloqueos

    path('api/v1/toggle_block/', views.toggle_block, name='toggle_block'),

    #Endpoint de creacion personalizada
    path('api/v1/create_worker/', views.create_worker, name='create_worker'),
    path('api/v1/edit_worker/<int:worker_id>/', views.edit_worker, name='edit_worker'),

    path('api/v1/send-reservation-email/', SendVerificationEmailView.as_view(), name='send_reservation_email'),
    path('api/v1/send-email/', views.send_email, name='send_email'),
    path('api/v1/send-verification-code-email/', views.send_verification_code_email, name='send_verification_code_email'),
    path('api/v1/days/', views.list_days, name='list_days'),

    # Nueva ruta para el endpoint marked_days
    path('api/v1/marked_days/', views.marked_days, name='marked_days'),

    # Nueva ruta para el endpoint day_blocks
    path('api/v1/day_blocks/', views.day_blocks, name='day_blocks'),

    # Ruta para el login de admin
    path('api/admin/login/', views.admin_login, name='admin_login'),

    path('api/v1/send-verification-code/', SendVerificationCodeView.as_view(), name='send_verification_code'),
    path('api/v1/confirm-verification-code/', ConfirmVerificationCodeView.as_view(), name='confirm_verification_code'),
    path('api/v1/create-verified-appointment/', views.create_verified_appointment, name='create_verified_appointment'),
    
     # Endpoints de disponibilidad
    path('api/v1/available_blocks/', views.available_blocks_view, name='available_blocks'),
    path('api/v1/worker_available_days/', views.worker_available_days, name='worker_available_days'),
]

   