// src/utils/csrf.ts

// Obtiene el valor de una cookie por nombre
export function getCookie(name: string): string | null {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

// Llama al endpoint /api/csrf/ para asegurarse de que la cookie CSRF esté presente
export async function ensureCsrfCookie() {
  await fetch('/api/csrf/', {
    credentials: 'include',
  });
}
