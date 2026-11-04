<template>
  <div class="gallery-container">
    <header class="header">
      <div class="actions">
        <input
          type="file"
          ref="fileInput"
          accept="image/*"
          style="display: none"
          @change="onFileSelected"
        />
        <button
          class="btn btn-primary"
          @click="allStats(list_img[0]?.bucket)"
          :disabled="list_img.length === 0"
        >
          Общая статистика
        </button>
        <button class="btn btn-primary" @click="triggerFileInput">Добавить</button>
        <button class="btn btn-secondary" @click="handleLogout">Выйти</button>
      </div>
    </header>

    <div class="gallery">
      <div v-if="loading" class="status-msg">Загрузка изображений...</div>
      <div v-else-if="list_img.length === 0" class="status-msg">Изображения не найдены</div>

      <div
        v-else
        v-for="imgObject in list_img"
        :key="imgObject.name"
        class="image-item"
        :data-name="imgObject.name"
        :data-bucket="imgObject.bucket"
      >
        <img :src="imgObject.src" :alt="imgObject.name" />

        <div class="item-actions">
          <button class="card-btn btn-stats" @click="handleStats(imgObject.name, imgObject.bucket)">Статистика</button>
          <button class="card-btn btn-share" @click="handleShare(imgObject.name, imgObject.bucket)">Поделиться</button>
          <button class="card-btn btn-delete" @click="deleteImg(imgObject.name)">Удалить</button>
        </div>
      </div>
    </div>

    <!-- Модальное окно: Редактор фото -->
    <Teleport to="body">
      <Transition name="modal-fade">
        <div v-if="isEditorOpen" class="modal-backdrop" @click.self="cancelEdit">
          <div class="modal-container editor-container" role="dialog" aria-modal="true">
            <header class="modal-header">
              <h3>Редактирование фото</h3>
              <button class="btn-close" @click="cancelEdit">&times;</button>
            </header>

            <section class="modal-body editor-body">
              <div class="editor-toolbar">
                <label class="tool-item">
                  <span>Цвет:</span>
                  <input type="color" v-model="brushColor" />
                </label>
                <label class="tool-item">
                  <span>Толщина:</span>
                  <input type="range" min="1" max="25" v-model.number="brushWidth" />
                  <span>{{ brushWidth }}px</span>
                </label>
                <button class="btn btn-secondary btn-sm" @click="resetToOriginal">Сбросить</button>
              </div>

              <div class="canvas-wrapper">
                <div v-if="editorError" class="editor-error" role="alert">{{ editorError }}</div>
                <div v-else-if="!editorReady" class="editor-loading">Подготовка изображения...</div>
                <canvas
                  ref="editorCanvas"
                  @mousedown="startDrawing"
                  @mousemove="draw"
                  @mouseup="stopDrawing"
                  @mouseleave="stopDrawing"
                ></canvas>
              </div>

              <div class="editor-actions">
                <button class="btn btn-secondary" @click="cancelEdit" :disabled="uploading">Отмена</button>
                <button class="btn btn-primary" @click="saveAndUpload" :disabled="uploading || !editorReady">
                  {{ uploading ? 'Загрузка...' : 'Загрузить' }}
                </button>
              </div>
            </section>
          </div>
        </div>
      </Transition>
    </Teleport>

    <!-- Модальное окно: Поделиться -->
    <Teleport to="body">
      <Transition name="modal-fade">
        <div
          v-if="isShareModalOpen"
          class="modal-backdrop"
          @click.self="closeShareModal"
        >
          <div class="modal-container" role="dialog" aria-modal="true">
            <header class="modal-header">
              <h3>Поделиться изображением</h3>
              <button class="btn-close" @click="closeShareModal">&times;</button>
            </header>

            <section class="modal-body">
              <div class="share-box">
                <input
                  type="text"
                  class="share-input"
                  :value="finalShareUrl"
                  readonly
                  @focus="$event.target.select()"
                />
                <button class="btn btn-copy" @click="copyUrl">
                  {{ isCopied ? 'Скопировано!' : 'Копировать' }}
                </button>
              </div>

              <div class="share-settings">
                <div class="setting-item">
                  <div class="toggle-wrapper">
                    <span class="setting-label">Ограничить по открытиям</span>
                    <label class="switch">
                      <input type="checkbox" v-model="limitViewsEnabled" />
                      <span class="slider"></span>
                    </label>
                  </div>
                  <div v-if="limitViewsEnabled" class="setting-input-wrapper">
                    <input
                      type="number"
                      min="1"
                      v-model.number="viewsLimit"
                      @input="validateViews"
                      class="number-input"
                      placeholder="Кол-во открытий"
                    />
                    <span class="input-hint">открытий</span>
                  </div>
                </div>

                <div class="setting-item">
                  <div class="toggle-wrapper">
                    <span class="setting-label">Ограничить по времени</span>
                    <label class="switch">
                      <input type="checkbox" v-model="limitTimeEnabled" />
                      <span class="slider"></span>
                    </label>
                  </div>
                  <div v-if="limitTimeEnabled" class="setting-input-wrapper">
                    <input
                      type="number"
                      min="1"
                      v-model.number="timeLimit"
                      @input="validateTime"
                      class="number-input"
                      placeholder="Время действия"
                    />
                    <span class="input-hint">минут</span>
                  </div>
                </div>
              </div>
            </section>
          </div>
        </div>
      </Transition>
    </Teleport>

    <!-- Модальное окно: Статистика -->
    <Teleport to="body">
      <Transition name="modal-fade">
        <div
          v-if="isStatsModalOpen"
          class="modal-backdrop"
          @click.self="closeStatsModal"
        >
          <div class="modal-container" role="dialog" aria-modal="true">
            <header class="modal-header">
              <h3>{{ isAllStatsMode ? 'Общая статистика' : 'Статистика просмотров' }}</h3>
              <button class="btn-close" @click="closeStatsModal">&times;</button>
            </header>

            <section class="modal-body">
              <div v-if="statsLoading" class="stats-loading">Загрузка статистики...</div>

              <div v-else class="stats-grid">
                <div class="stat-card clickable" @click="openChart('day')">
                  <span class="stat-label">За день</span>
                  <span class="stat-value">{{ statsData.watch_day }}</span>
                </div>
                <div class="stat-card clickable" @click="openChart('week')">
                  <span class="stat-label">За неделю</span>
                  <span class="stat-value">{{ statsData.watch_week }}</span>
                </div>
                <div class="stat-card clickable" @click="openChart('month')">
                  <span class="stat-label">За месяц</span>
                  <span class="stat-value">{{ statsData.watch_month }}</span>
                </div>
                <div class="stat-card clickable" @click="openChart('year')">
                  <span class="stat-label">За год</span>
                  <span class="stat-value">{{ statsData.watch_year }}</span>
                </div>
              </div>
            </section>
          </div>
        </div>
      </Transition>
    </Teleport>

    <!-- Модальное окно: Интерактивный график Chart.js -->
    <Teleport to="body">
      <Transition name="modal-fade">
        <div
          v-if="isChartModalOpen"
          class="modal-backdrop"
          @click.self="closeChartModal"
        >
          <div class="modal-container chart-container" role="dialog" aria-modal="true">
            <header class="modal-header">
              <h3>{{ isAllStatsMode ? 'Общий график' : 'График просмотров' }}</h3>
              <button class="btn-close" @click="closeChartModal">&times;</button>
            </header>

            <section class="modal-body chart-body">
              <div v-if="chartLoading" class="stats-loading">Построение графика...</div>

              <div v-else-if="chartError" class="stats-loading" style="color: #ef4444;">
                {{ chartError }}
              </div>

              <div v-else-if="chartDates && chartDates.length" class="chart-wrapper">
                <Line :key="chartDates.join(',')" :data="computedChartData" :options="chartOptions" />
              </div>

              <div v-else class="stats-loading">Нет данных для графика</div>
            </section>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue';
import api from '../services/api.js';
import router from '../router/index.js';

import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import { Line } from 'vue-chartjs';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const fileInput = ref(null);
const selectedFile = ref(null);
const uploading = ref(false);

const triggerFileInput = () => {
  fileInput.value.click();
};

// --- Редактор холста (Canvas) ---
const isEditorOpen = ref(false);
const editorReady = ref(false);
const editorError = ref('');
const editorCanvas = ref(null);
const originalFileName = ref('');
const brushColor = ref('#ff0000');
const brushWidth = ref(4);

let isDrawing = false;
let ctx = null;
let originalImageObj = null;

const onFileSelected = async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  originalFileName.value = file.name;
  editorReady.value = false;
  editorError.value = '';
  event.target.value = '';

  if (!file.type.startsWith('image/')) {
    editorError.value = 'Выберите файл изображения.';
    isEditorOpen.value = true;
    return;
  }

  try {
    const imageSrc = await new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = () => reject(new Error('Не удалось прочитать файл.'));
      reader.readAsDataURL(file);
    });
    await initCanvasEditor(imageSrc);
  } catch (error) {
    editorError.value = error.message || 'Не удалось открыть изображение.';
    isEditorOpen.value = true;
  }
};

const initCanvasEditor = async (imageSrc) => {
  isEditorOpen.value = true;
  editorReady.value = false;
  await nextTick();

  const canvas = editorCanvas.value;
  if (!canvas) throw new Error('Не удалось открыть редактор изображения.');

  originalImageObj = new Image();
  await new Promise((resolve, reject) => {
    originalImageObj.onload = resolve;
    originalImageObj.onerror = () => reject(new Error('Не удалось декодировать изображение.'));
    originalImageObj.src = imageSrc;
  });

  const maxWidth = 900;
  const scale = Math.min(1, maxWidth / originalImageObj.width);
  canvas.width = Math.max(1, Math.round(originalImageObj.width * scale));
  canvas.height = Math.max(1, Math.round(originalImageObj.height * scale));

  ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Браузер не смог подготовить холст для изображения.');
  ctx.drawImage(originalImageObj, 0, 0, canvas.width, canvas.height);
  editorReady.value = true;
};

const resetToOriginal = () => {
  if (!ctx || !originalImageObj || !editorCanvas.value) return;
  ctx.clearRect(0, 0, editorCanvas.value.width, editorCanvas.value.height);
  ctx.drawImage(originalImageObj, 0, 0, editorCanvas.value.width, editorCanvas.value.height);
};

const startDrawing = (e) => {
  isDrawing = true;
  draw(e);
};

const stopDrawing = () => {
  isDrawing = false;
  if (ctx) ctx.beginPath();
};

const draw = (e) => {
  if (!isDrawing || !ctx) return;
  const rect = editorCanvas.value.getBoundingClientRect();
  const x = e.clientX - rect.left;
  const y = e.clientY - rect.top;

  ctx.lineWidth = brushWidth.value;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.strokeStyle = brushColor.value;

  ctx.lineTo(x, y);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(x, y);
};

const cancelEdit = () => {
  isEditorOpen.value = false;
  selectedFile.value = null;
};

// Отправка на бэкенд
const handleAdd = async () => {
  if (!selectedFile.value) return false;

  const formData = new FormData();
  formData.append('image', selectedFile.value);

  uploading.value = true;
  try {
    const response = await api.post('/image/upload/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    if (response.data?.error) throw new Error(response.data.error);
    console.log('Успешно загружено:', response.data);
    await fetchImages();
    isEditorOpen.value = false;
    return true;
  } catch (error) {
    console.error('Ошибка при загрузке:', error);
    editorError.value = 'Не удалось загрузить фото. Проверьте соединение и попробуйте ещё раз.';
    return false;
  } finally {
    uploading.value = false;
    selectedFile.value = null;
  }
};

const saveAndUpload = async () => {
  if (!editorReady.value || !editorCanvas.value || uploading.value) return;
  editorError.value = '';
  uploading.value = true;
  try {
    const blob = await new Promise((resolve, reject) => {
      editorCanvas.value.toBlob((result) => {
        if (result) resolve(result);
        else reject(new Error('Не удалось подготовить изображение к загрузке.'));
      }, 'image/png');
    });
    // Формируем имя файла с расширением .png
    const baseName = originalFileName.value.substring(0, originalFileName.value.lastIndexOf('.')) || 'image';
    const uploadName = `${baseName}_edited.png`;

    selectedFile.value = new File([blob], uploadName, { type: 'image/png' });
    await handleAdd();
  } catch (error) {
    console.error('Ошибка подготовки изображения:', error);
    editorError.value = error.message || 'Не удалось подготовить изображение к загрузке.';
  } finally {
    uploading.value = false;
  }
};

// --- Галерея ---
const list_img = ref([]);
const loading = ref(true);

const fetchImages = async () => {
  loading.value = true;
  try {
    const response = await api.get('/image/get-all-image/');
    const items = Array.isArray(response.data) ? response.data : (response.data?.images || []);

    list_img.value = items.map(item => {
      const extension = item.name?.split('.').pop()?.toLowerCase();
      const contentType = item.content_type || ({
        jpg: 'image/jpeg',
        jpeg: 'image/jpeg',
        png: 'image/png',
        gif: 'image/gif',
        webp: 'image/webp',
        bmp: 'image/bmp',
        svg: 'image/svg+xml',
        avif: 'image/avif',
      }[extension] || 'image/jpeg');
      return {
        name: item.name,
        src: `data:${contentType};base64,${item.img}`,
        bucket: item.bucket,
      };
    });
  } catch (error) {
    console.error('Ошибка при загрузке картинок:', error);
  } finally {
    loading.value = false;
  }
};

const handleLogout = async () => {
  try {
    await api.post('/auth/logout/');
  } catch (error) {
    console.log('Сессия на сервере уже была недействительна:', error);
  } finally {
    await router.push('/login');
  }
};

// --- Статистика ---
const isStatsModalOpen = ref(false);
const statsLoading = ref(false);
const isAllStatsMode = ref(false);

const statsData = ref({
  watch_day: 0,
  watch_week: 0,
  watch_month: 0,
  watch_year: 0
});

const currentStatsName = ref('');
const currentStatsBucket = ref('');

const handleStats = async (name, bucket = '') => {
  isAllStatsMode.value = false;
  isStatsModalOpen.value = true;
  statsLoading.value = true;

  try {
    const clear_name = name.split('.').slice(0, -1).join('.');
    currentStatsName.value = clear_name;
    currentStatsBucket.value = bucket || (list_img.value.find(i => i.name === name)?.bucket || '');

    const response = await api.get('/image/stats/' + clear_name);
    statsData.value = response.data;
  } catch (error) {
    console.error('Ошибка получения статистики:', error);
    statsData.value = {
      watch_day: 0,
      watch_week: 0,
      watch_month: 0,
      watch_year: 0
    };
  } finally {
    statsLoading.value = false;
  }
};

const allStats = async (bucket) => {
  isAllStatsMode.value = true;
  isStatsModalOpen.value = true;
  statsLoading.value = true;

  try {
    const targetBucket = bucket || (list_img.value.length > 0 ? list_img.value[0].bucket : '');
    currentStatsName.value = '';
    currentStatsBucket.value = targetBucket;

    const endpoint = targetBucket ? `/image/all-stats/${targetBucket}` : '/image/all-stats/';
    const response = await api.get(endpoint);

    statsData.value = response.data || {
      watch_day: 0,
      watch_week: 0,
      watch_month: 0,
      watch_year: 0
    };
  } catch (error) {
    console.error('Ошибка получения общей статистики:', error);
    statsData.value = {
      watch_day: 0,
      watch_week: 0,
      watch_month: 0,
      watch_year: 0
    };
  } finally {
    statsLoading.value = false;
  }
};

const closeStatsModal = () => {
  isStatsModalOpen.value = false;
};

// --- График Chart.js ---
const isChartModalOpen = ref(false);
const chartLoading = ref(false);
const chartError = ref('');
const chartDates = ref([]);
const chartCounts = ref([]);

const computedChartData = computed(() => ({
  labels: chartDates.value,
  datasets: [
    {
      label: 'Просмотры',
      backgroundColor: '#f87979',
      borderColor: '#e5e7eb',
      borderWidth: 2,
      pointBackgroundColor: '#f87979',
      pointBorderColor: '#f87979',
      pointRadius: 4,
      pointHoverRadius: 6,
      tension: 0,
      data: chartCounts.value
    }
  ]
}));

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'top',
      align: 'end',
      labels: {
        boxWidth: 28,
        boxHeight: 12,
        color: '#4b5563',
        font: { size: 12 }
      }
    },
    tooltip: { enabled: true }
  },
  scales: {
    x: {
      grid: { color: '#f1f5f9' },
      ticks: { color: '#6b7280' }
    },
    y: {
      beginAtZero: true,
      suggestedMax: 5,
      ticks: {
        stepSize: 1,
        precision: 0,
        color: '#6b7280'
      },
      grid: { color: '#e2e8f0' }
    }
  }
};

const openChart = async (periodType) => {
  isChartModalOpen.value = true;
  chartLoading.value = true;
  chartError.value = '';
  chartDates.value = [];
  chartCounts.value = [];

  try {
    const requestParams = {
      bucket_name: currentStatsBucket.value,
      period: periodType
    };

    if (!isAllStatsMode.value && currentStatsName.value) {
      requestParams.key = currentStatsName.value;
    }

    const response = await api.get('g/', { params: requestParams });

    let resData = response.data;
    if (typeof resData === 'string') {
      try {
        resData = JSON.parse(resData);
      } catch (e) {
        console.error('Ошибка парсинга:', e);
      }
    }

    const rawX = resData?.hours || resData?.days || resData?.dates || [];
    const rawY = resData?.counts || [];

    if (Array.isArray(rawX) && rawX.length > 0) {
      if (periodType === 'day' && typeof rawX[0] === 'number') {
        chartDates.value = rawX.map(h => `${String(h).padStart(2, '0')}:00`);
      } else {
        chartDates.value = rawX.map(d => String(d));
      }
    }

    chartCounts.value = Array.isArray(rawY) ? rawY.map(Number) : [];
  } catch (error) {
    console.error('Ошибка загрузки графика:', error);
    chartError.value = error.response?.data?.error || error.message || 'Ошибка загрузки данных';
  } finally {
    chartLoading.value = false;
  }
};

const closeChartModal = () => {
  isChartModalOpen.value = false;
  chartDates.value = [];
  chartCounts.value = [];
  chartError.value = '';
};

// --- Шаринг ---
const baseShareUrl = ref('');
const isShareModalOpen = ref(false);
const isCopied = ref(false);

const limitViewsEnabled = ref(false);
const viewsLimit = ref(1);

const limitTimeEnabled = ref(false);
const timeLimit = ref(1);
const shareCreatedAt = ref(null);

const validateViews = () => {
  if (viewsLimit.value === null || viewsLimit.value === '' || viewsLimit.value < 1) {
    viewsLimit.value = 1;
  } else {
    viewsLimit.value = Math.floor(viewsLimit.value);
  }
};

const validateTime = () => {
  if (timeLimit.value === null || timeLimit.value === '' || timeLimit.value < 1) {
    timeLimit.value = 1;
  } else {
    timeLimit.value = Math.floor(timeLimit.value);
  }
};

const finalShareUrl = computed(() => {
  if (!baseShareUrl.value) return '';

  const params = new URLSearchParams();

  params.append('has_limit', limitViewsEnabled.value ? 'true' : 'false');
  if (limitViewsEnabled.value) {
    params.append('views_limit', String(viewsLimit.value || 1));
  }

  params.append('has_time_limit', limitTimeEnabled.value ? 'true' : 'false');
  if (limitTimeEnabled.value) {
    params.append('time_limit', String(timeLimit.value || 1));
    params.append('created_at', shareCreatedAt.value);
  }

  return `${baseShareUrl.value}?${params.toString()}`;
});

const handleShare = (name, bucket_name) => {
  const clear_name = name.split('.').slice(0, -1).join('.');
  baseShareUrl.value = `http://localhost:8000/s/${bucket_name}/${clear_name}`;

  shareCreatedAt.value = new Date().toISOString();

  limitViewsEnabled.value = false;
  viewsLimit.value = 1;
  limitTimeEnabled.value = false;
  timeLimit.value = 1;
  isCopied.value = false;
  isShareModalOpen.value = true;
};

const copyUrl = async () => {
  if (!finalShareUrl.value) return;

  try {
    await navigator.clipboard.writeText(finalShareUrl.value);
    isCopied.value = true;
    setTimeout(() => {
      isCopied.value = false;
    }, 2000);
  } catch (err) {
    console.error('Не удалось скопировать ссылку:', err);
  }
};

const closeShareModal = () => {
  isShareModalOpen.value = false;
};

const deleteImg = async (name) => {
  try {
    await api.delete('/image/delete/', { params: { name } });
    list_img.value = list_img.value.filter(image => image.name !== name);
    console.log('Удалена картинка:', name);
  } catch (error) {
    console.error('Ошибка при удалении:', error);
  }
};

onMounted(() => {
  fetchImages();
});
</script>

<style scoped>
.gallery-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.header {
  display: flex;
  justify-content: flex-end;
  padding: 16px;
}

.actions {
  display: flex;
  gap: 12px;
}

.btn {
  padding: 8px 16px;
  border-radius: 6px;
  border: 1px solid transparent;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.2s ease, background-color 0.2s ease;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn:not(:disabled):hover {
  opacity: 0.85;
}

.btn-primary {
  background-color: #2563eb;
  color: #ffffff;
}

.btn-secondary {
  background-color: #e5e7eb;
  color: #1f2937;
}

.btn-sm {
  padding: 4px 10px;
  font-size: 12px;
}

.gallery {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 16px;
  padding: 16px;
}

.status-msg {
  grid-column: 1 / -1;
  text-align: center;
  color: #6b7280;
  padding: 40px;
}

.image-item {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  aspect-ratio: 1;
  background-color: #f1f3f5;
}

.image-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  transition: transform 0.3s ease;
}

.image-item:hover img {
  transform: scale(1.04);
}

.item-actions {
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.7) 0%, rgba(0, 0, 0, 0) 65%);
  display: flex;
  flex-direction: row;
  flex-wrap: nowrap;
  align-items: flex-end;
  justify-content: center;
  gap: 6px;
  padding: 12px 6px;
  opacity: 0;
  transition: opacity 0.2s ease-in-out;
}

.image-item:hover .item-actions {
  opacity: 1;
}

.card-btn {
  border: none;
  outline: none;
  cursor: pointer;
  padding: 6px 8px;
  font-size: 11px;
  font-weight: 500;
  border-radius: 6px;
  white-space: nowrap;
  transition: background-color 0.2s, transform 0.1s;
}

.card-btn:active {
  transform: scale(0.96);
}

.btn-stats {
  background-color: #0f766e;
  color: #ffffff;
}

.btn-stats:hover {
  background-color: #115e59;
}

.btn-share {
  background-color: #ffffff;
  color: #212529;
}

.btn-share:hover {
  background-color: #e9ecef;
}

.btn-delete {
  background-color: #ff4d4f;
  color: #ffffff;
}

.btn-delete:hover {
  background-color: #d9363e;
}

.modal-backdrop {
  position: fixed;
  inset: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-container {
  background: #ffffff;
  border-radius: 10px;
  width: 90%;
  max-width: 440px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.editor-container {
  max-width: 920px;
  width: 95%;
}

.editor-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: center;
}

.editor-toolbar {
  display: flex;
  gap: 16px;
  align-items: center;
  width: 100%;
  padding-bottom: 8px;
  border-bottom: 1px solid #f1f5f9;
}

.tool-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #374151;
}

.canvas-wrapper {
  max-width: 100%;
  max-height: 65vh;
  overflow: auto;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  background: #f8fafc;
}

.editor-loading,
.editor-error {
  padding: 16px;
  text-align: center;
}

.editor-error {
  color: #b91c1c;
}

canvas {
  display: block;
  cursor: crosshair;
}

.editor-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  width: 100%;
  margin-top: 8px;
}

.chart-container {
  max-width: 700px;
  width: 95%;
}

.modal-header {
  padding: 16px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #f1f3f5;
}

.modal-header h3 {
  margin: 0;
  font-size: 1.1rem;
  color: #212529;
}

.btn-close {
  background: transparent;
  border: none;
  font-size: 1.5rem;
  line-height: 1;
  cursor: pointer;
  color: #888;
}

.btn-close:hover {
  color: #000;
}

.modal-body {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.share-box {
  display: flex;
  gap: 8px;
  align-items: center;
}

.share-input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 13px;
  background-color: #f9fafb;
  color: #1f2937;
  outline: none;
}

.share-input:focus {
  border-color: #2563eb;
  background-color: #ffffff;
}

.btn-copy {
  padding: 8px 14px;
  background-color: #2563eb;
  color: #ffffff;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  transition: background-color 0.2s ease;
}

.btn-copy:hover {
  background-color: #1d4ed8;
}

.share-settings {
  display: flex;
  flex-direction: column;
  gap: 12px;
  border-top: 1px solid #f1f5f9;
  padding-top: 14px;
}

.setting-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.toggle-wrapper {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.setting-label {
  font-size: 13px;
  color: #374151;
  font-weight: 500;
}

.setting-input-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
}

.number-input {
  width: 100px;
  padding: 6px 10px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 13px;
  outline: none;
}

.number-input:focus {
  border-color: #2563eb;
}

.input-hint {
  font-size: 12px;
  color: #6b7280;
}

.switch {
  position: relative;
  display: inline-block;
  width: 40px;
  height: 22px;
}

.switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.slider {
  position: absolute;
  cursor: pointer;
  inset: 0;
  background-color: #cbd5e1;
  transition: 0.25s ease;
  border-radius: 22px;
}

.slider:before {
  position: absolute;
  content: "";
  height: 16px;
  width: 16px;
  left: 3px;
  bottom: 3px;
  background-color: white;
  transition: 0.25s ease;
  border-radius: 50%;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
}

input:checked + .slider {
  background-color: #2563eb;
}

input:checked + .slider:before {
  transform: translateX(18px);
}

.stats-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.stat-card {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
}

.stat-card.clickable {
  cursor: pointer;
}

.stat-card.clickable:hover {
  transform: translateY(-2px);
  border-color: #0f766e;
  box-shadow: 0 4px 10px rgba(15, 118, 110, 0.1);
}

.stat-label {
  font-size: 12px;
  color: #64748b;
  font-weight: 500;
}

.stat-value {
  font-size: 22px;
  font-weight: 700;
  color: #0f766e;
}

.stats-loading {
  text-align: center;
  color: #64748b;
  padding: 20px 0;
}

.chart-body {
  align-items: center;
  justify-content: center;
}

.chart-wrapper {
  position: relative;
  width: 100%;
  height: 340px;
}

.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.2s ease;
}

.modal-fade-enter-active .modal-container,
.modal-fade-leave-active .modal-container {
  transition: transform 0.2s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.modal-fade-enter-from .modal-container,
.modal-fade-leave-to .modal-container {
  transform: scale(0.96);
}
</style>
