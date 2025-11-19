import { defineStore } from 'pinia'

export interface AppointmentFormState {
  name: string;
  email: string;
  service: string;
  day: string;
  dni: string;
  phone: string;
  notes: string;
  worker: string;
  time: {
    start: string;
    end: string;
  };
}

export const useAppointmentFormStore = defineStore('appointmentForm', {
  state: (): AppointmentFormState => ({
    name: '',
    email: '',
    service: '',
    day: '',
    dni: '',
    phone: '',
    notes: '',
    worker: '',
    time: {
      start: '',
      end: ''
    }
  }),
  actions: {
    fillForm(data: Partial<AppointmentFormState>) {
      Object.assign(this, data)
    },
    clearForm() {
      this.name = ''
      this.email = ''
      this.service = ''
      this.day = ''
      this.dni = ''
      this.phone = ''
      this.notes = ''
      this.worker = ''
      this.time = { start: '', end: '' }
    }
  }
})
