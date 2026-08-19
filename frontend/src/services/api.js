import axios from 'axios';
import router from "../router/index.js";


const REFRESH_TOKEN_URL = 'http://localhost:8000/api/token/refresh/';


const api = axios.create({
  baseURL: 'http://localhost:8000/api/',
  timeout: 5000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Флаги и очередь для параллельных запросов
let isRefreshing = false;
let failedQueue = [];

const processQueue = (error) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve();
    }
  });
  failedQueue = [];
};

// ==========================================
// Response Interceptor: обработка 401 и Refresh
// ==========================================
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (!error.response) {
      return Promise.reject(error);
    }
    // Если ошибка 401 и это не повторная попытка
    if (error.response?.status === 401 && !originalRequest._retry) {
      // Защита от бесконечного цикла: если сам рефреш вернул 401
      if (originalRequest.url === REFRESH_TOKEN_URL) {
        router.push('/login')
        return Promise.reject(error);
      }

      originalRequest._retry = true;

      // Если рефреш уже выполняется другим запросом — ждем его в очереди
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        })
          .then(() => api(originalRequest))
          .catch((err) => Promise.reject(err));
      }

      isRefreshing = true;

      try {
        // Запрос на рефреш через чистый axios (куки отправятся автоматически)
        await axios.post(
          REFRESH_TOKEN_URL,
          {},
          { withCredentials: true }
        );

        // Уведомляем запросы в очереди, что куки обновлены
        processQueue(null);

        // Повторяем исходный запрос с новыми куками
        return api(originalRequest);
      } catch (refreshError) {
        processQueue(refreshError);
        router.push('/login')
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

export default api;