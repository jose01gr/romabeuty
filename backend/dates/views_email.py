from django.core.mail import send_mail
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class SendVerificationEmailView(APIView):
    def post(self, request):
        to_email = request.data.get('email')
        subject = request.data.get('subject', 'Verificación de cita')
        body = request.data.get('body', 'Tu cita ha sido creada exitosamente.')
        try:
            send_mail(
                subject,
                body,
                None,  # Usa DEFAULT_FROM_EMAIL
                [to_email],
                fail_silently=False,
            )
            return Response({'success': True}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
