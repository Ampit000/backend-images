<template>
  <div class="register-container">
    <h2>{{ isLoginMode ? 'Вход' : 'Регистрация' }}</h2>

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

      <button type="submit" class="submit-btn" :disabled="isLoading">
        {{ isLoading ? 'Загрузка...' : (isLoginMode ? 'Вход' : 'Зарегистрироваться') }}
      </button>

      <div class="toggle-mode">
        <button type="button" class="link-btn" @click="toggleMode">
          {{ isLoginMode ? 'У меня нет аккаунта' : 'У меня уже есть аккаунт' }}
        </button>
      </div>

      <!-- Вывод сообщений об ошибке или успехе -->
      <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
      <p v-if="successMessage" class="success">{{ successMessage }}</p>
    </form>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { useRouter } from 'vue-router';
import api from '../services/api';

const router = useRouter();

const isLoginMode = ref(true);

const formData = reactive({
  username: '',
  password: ''
});

// Состояния интерфейса
const isLoading = ref(false);
const errorMessage = ref('');
const successMessage = ref('');

const toggleMode = () => {
  isLoginMode.value = !isLoginMode.value;
  errorMessage.value = '';
  successMessage.value = '';
};

// Функция отправки формы
const submitForm = async () => {
  isLoading.value = true;
  errorMessage.value = '';
  successMessage.value = '';

  const endpoint = isLoginMode.value ? 'auth/login/' : 'auth/registration/';

  try {
    const response = await api.post(endpoint, formData);

    successMessage.value = isLoginMode.value
      ? 'Вход выполнен успешно!'
      : 'Регистрация прошла успешно!';

    // Очистка формы
    formData.username = '';
    formData.password = '';

    router.push('/home');
  } catch (error) {
    if (error.response?.data) {
      const data = error.response.data;
      errorMessage.value = data.detail || data.username?.[0] || 'Ошибка при обработке запроса';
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

h2 {
  text-align: center;
  margin-top: 0;
  margin-bottom: 20px;
}

.form-group {
  margin-bottom: 20px;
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

.submit-btn {
  width: 100%;
  padding: 10px;
  background-color: #4CAF50;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.submit-btn:disabled {
  background-color: #a0d4a1;
  cursor: not-allowed;
}

.toggle-mode {
  text-align: center;
  margin-top: 15px;
}

.link-btn {
  background: none;
  border: none;
  color: #0066cc;
  text-decoration: underline;
  cursor: pointer;
  padding: 0;
  font-size: 14px;
}

.link-btn:hover {
  color: #004499;
}

.error {
  color: red;
  margin-top: 10px;
  text-align: center;
}

.success {
  color: green;
  margin-top: 10px;
  text-align: center;
}
</style>