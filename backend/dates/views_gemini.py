from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.conf import settings
import requests

@api_view(['POST'])
@permission_classes([AllowAny])
def gemini_proxy(request):
    """
    Proxy seguro para Gemini. Espera { text: '...' }
    """
    text = request.data.get('text')
    if not text:
        return Response({'error': 'Falta el texto.'}, status=400)
    url = settings.GEMINI_URL
    api_key = settings.GEMINI_API_KEY
    headers = {'Content-Type': 'application/json', 'X-goog-api-key': api_key}
    payload = {
        'contents': [
            {'parts': [{'text': text}]}
        ]
    }
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=15)
        r.raise_for_status()
        data = r.json()
        # Extraer respuesta de Gemini
        answer = data.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', 'Sin respuesta.')
        return Response({'answer': answer})
    except Exception as e:
        return Response({'error': 'Error consultando Gemini.'}, status=500)
