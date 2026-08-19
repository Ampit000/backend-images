<script setup>
import { ref, onMounted } from 'vue';
import { RouterLink, RouterView, useRouter } from 'vue-router';
import api from './services/api.js';

const router = useRouter();

// Состояние авторизации пользователя
const isAuthenticated = ref(false);
const user = ref(null);

// Проверка сессии при загрузке компонента
const checkAuth = async () => {
  try {
    // Эндпоинт получения текущего профиля (бэкенд проверит cookie)
    const response = await api.get('/auth/user/');
    user.value = response.data;
    isAuthenticated.value = true;
  } catch (error) {
    isAuthenticated.value = false;
    user.value = null;
  }
};

// Функция выхода из системы
const handleLogout = async () => {
  try {
    // Сервер должен вернуть Set-Cookie с истекшим сроком для очистки токенов
    await api.post('/auth/logout/');
  } catch (error) {
    console.error('Ошибка при выходе:', error);
  } finally {
    isAuthenticated.value = false;
    user.value = null;
    router.push({ name: 'login' });
  }
};

onMounted(() => {
  checkAuth();
});
</script>

<template>
  <header>
    <nav>
      <!-- Ссылки для неавторизованных пользователей -->
      <template v-if="!isAuthenticated">
        <RouterLink to="/register">registration</RouterLink>
        <RouterLink :to="{ name: 'login' }">log in</RouterLink>
      </template>

      <!-- Навигация и кнопка выхода для авторизованных пользователей -->
      <template v-else>
        <span>Привет, {{ user?.username || 'пользователь' }}</span>
        <button @click="handleLogout" class="logout-btn">Выйти</button>
      </template>
    </nav>
  </header>

  <main>
    <RouterView />
  </main>
</template>

<style scoped>
nav {
  display: flex;
  gap: 15px;
  align-items: center;
  padding: 10px;
}

.router-link-active {
  font-weight: bold;
  color: #42b883;
}

.logout-btn {
  background: none;
  border: 1px solid #ccc;
  padding: 5px 10px;
  cursor: pointer;
  border-radius: 4px;
}
</style>