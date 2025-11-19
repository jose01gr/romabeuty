import axios from 'axios';
import { getCookie } from './utils/csrf';

// Configura axios para CSRF
axios.defaults.xsrfCookieName = 'csrftoken';
axios.defaults.xsrfHeaderName = 'X-CSRFToken';
// axios.defaults.withCredentials = true; // Desactivado para evitar problemas CORS si no usas cookies

axios.interceptors.request.use(config => {
  const unsafeMethods = ['post', 'put', 'patch', 'delete'];
  if (config.method && unsafeMethods.includes(config.method)) {
    const token = getCookie('csrftoken');
    if (token) {
      config.headers = config.headers || {};
      config.headers['X-CSRFToken'] = token;
    }
  }
  return config;
});

export default axios;
