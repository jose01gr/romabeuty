import { createApp } from "vue";
import "./style.css";
import App from "./App.vue";
import router from "./router";
import { createPinia } from 'pinia';

import { ensureCsrfCookie } from './utils/csrf';
import './axiosConfig';

const app = createApp(App);
const pinia = createPinia();
app.use(pinia);
app.use(router);

// Garantiza que la cookie CSRF esté presente al iniciar la app
ensureCsrfCookie();

app.mount("#app");
