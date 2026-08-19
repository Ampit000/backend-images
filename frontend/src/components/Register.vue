<template>
  <div class="register-container">
    <h2>Регистрация</h2>

    <form @submit.prevent="submitForm" class="register-form">
      <div class="form-group">
        <label for="username">Имя пользователя:</label>
        <input
          type="text"
          id="username"
          v-model="formData.username"
          required
          placeholder="Введите логин"
        />
      </div>

      <div class="form-group">
        <label for="password">Пароль:</label>
        <input
          type="password"
          id="password"
          v-model="formData.password"
          required
          placeholder="Введите пароль"
        />
      </div>

      <button type="submit" :disabled="isLoading">
        {{ isLoading ? 'Регистрация...' : 'Зарегистрироваться' }}
      </button>

      <!-- Вывод сообщений об ошибке или успехе -->
      <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
      <p v-if="successMessage" class="success">{{ successMessage }}</p>
    </form>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';
import {jwtDecode} from "jwt-decode";
import api from '../services/api';

const router = useRouter();

const formData = reactive({
  username: '',
  password: ''
});

// Состояния интерфейса
const isLoading = ref(false);
const errorMessage = ref('');
const successMessage = ref('');

// Функция отправки формы
const submitForm = async () => {
  isLoading.value = true;
  errorMessage.value = '';
  successMessage.value = '';

  try {
    // Отправляем POST-запрос с данными формы

    const response = await api.post('auth/registration/', formData);

    successMessage.value = 'Регистрация прошла успешно!';

    // Очистка формы
    formData.username = '';
    formData.password = '';

    router.push('/home');

  } catch (error) {
    // Обработка ошибок Axios (ответ от сервера с кодом 4xx/5xx)
    if (error.response?.data) {
      const data = error.response.data;
      errorMessage.value = data.detail || data.username?.[0] || 'Ошибка при регистрации';
    } else {
      errorMessage.value = error.message || 'Ошибка сети';
    }
  } finally {
    isLoading.value = false;
  }
};
</script>
<style scoped>
.register-container {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);

  width: 100%;
  max-width: 400px;
  padding: 25px;
  border: 1px solid #ccc;
  border-radius: 8px;
  box-sizing: border-box;
}
.form-group {
  margin-bottom: 25px;
}
.form-group label {
  display: block;
  margin-bottom: 5px;
}
.form-group input {
  width: 100%;
  padding: 8px;
  box-sizing: border-box;
}
button {
  width: 100%;
  padding: 10px;
  background-color: #4CAF50;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
button:disabled {
  background-color: #a0d4a1;
}
.error {
  color: red;
  margin-top: 10px;
}
.success {
  color: green;
  margin-top: 10px;
}
</style>