from django.core.mail import send_mail
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
import random
import string

class SendVerificationCodeView(APIView):
    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({'error': 'Email requerido'}, status=status.HTTP_400_BAD_REQUEST)
        # Generar código de 6 dígitos
        code = ''.join(random.choices(string.digits, k=6))
        cache.set(f'verify_code_{email}', code, timeout=600)  # 10 minutos
        subject = 'Código de verificación para agendar cita'
        body = f'Tu código de verificación es: {code}'
        try:
            send_mail(subject, body, None, [email], fail_silently=False)
            return Response({'success': True}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ConfirmVerificationCodeView(APIView):
    def post(self, request):
        email = request.data.get('email')
        code = request.data.get('code')
        if not email or not code:
            return Response({'error': 'Email y código requeridos'}, status=status.HTTP_400_BAD_REQUEST)
        saved_code = cache.get(f'verify_code_{email}')
        if saved_code == code:
            cache.delete(f'verify_code_{email}')
            return Response({'success': True}, status=status.HTTP_200_OK)
        else:
            return Response({'success': False, 'error': 'Código incorrecto'}, status=status.HTTP_400_BAD_REQUEST)
