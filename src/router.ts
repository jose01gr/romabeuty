import { createRouter, createWebHistory } from "vue-router";
import Home from "./pages/Home.vue";
import Appointments from "./pages/dashboard/Appointment.vue";
import Dashboard from "./pages/Dashboard.vue";
import AppointmentDetails from "./pages/AppointmentDetails.vue";
import Login from "./pages/Login.vue"; // Importa el componente Login

const routes = [
  {
    path: "/login", // Define la ruta para el login
    name: "login",
    component: Login,
  },
  {
    path: "/reserva-citas",
    name: "reserva-citas",
    component: () => import("./pages/ReservaCitas.vue"),
  },
  {
    path: "/",
    name: "Home",
    component: Home,
  },
  {
    path: '/appointment-details/:appointmentId',
    name: 'appointment-details',
    component: AppointmentDetails,
    props: true
  },
  {
    path: "/dashboard",
    name: "dashboard",
    component: Dashboard,
    meta: { requiresAuth: true }, // Agrega meta para proteger la ruta
    children: [
      {
        path: "",
        name: "appointments",
        component: Appointments,
      },
      {
        path: "professionals",
        name: "professionals",
        component: () => import("./pages/dashboard/Professionals.vue"),
      },
      {
        path: "services",
        name: "services",
        component: () => import("./pages/dashboard/Services.vue"),
      },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

// Guard de navegación
router.beforeEach((to, from, next) => {
  if (to.meta.requiresAuth && !localStorage.getItem("adminToken")) {
    next("/login"); // Redirige al login si no está autenticado
  } else {
    next(); // Permite el acceso
  }
});

export default router;
