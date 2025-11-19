import axios from 'axios'

// Ahora usamos el proxy del backend
const GEMINI_PROXY_URL = '/api/v1/gemini_proxy/'

export async function askGemini(text: string): Promise<string> {
  try {
    const res = await axios.post(GEMINI_PROXY_URL, { text })
    return res.data?.answer || 'Sin respuesta.'
  } catch (err) {
    return 'Error consultando Gemini.'
  }
}
