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
      >
        <img :src="imgObject.src" :alt="imgObject.name" />

        <div class="item-actions">
          <button class="card-btn btn-share" @click="handleShare(imgObject.name)">Поделиться</button>
          <button class="card-btn btn-delete" @click="deleteImg(imgObject.name)">Удалить</button>
        </div>
      </div>
    </div>

    <!-- Модальное окно "Поделиться" -->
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
                :value="shareUrl"
                readonly
                @focus="$event.target.select()"
              />
              <button class="btn btn-copy" @click="copyUrl">
                {{ isCopied ? 'Скопировано!' : 'Копировать' }}
              </button>
            </div>
          </section>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '../services/api.js';
import router from "../router/index.js";

const fileInput = ref(null);
const selectedFile = ref(null);

const triggerFileInput = () => {
  fileInput.value.click();
};

const onFileSelected = (event) => {
  const file = event.target.files[0];
  if (file) {
    selectedFile.value = file;
    handleAdd();
  }
  event.target.value = '';
};

const handleAdd = async () => {
  if (!selectedFile.value) return;

  const formData = new FormData();
  formData.append("image", selectedFile.value);

  try {
    const response = await api.post("/image/upload/", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    fetchImages();
    console.log("Успешно загружено:", response.data);
  } catch (error) {
    console.error("Ошибка при загрузке:", error);
  }
};

const list_img = ref([]);
const loading = ref(true);

const fetchImages = async () => {
  loading.value = true;
  try {
    const response = await api.get("/image/get-all-image/");
    const items = Array.isArray(response.data) ? response.data : (response.data?.images || []);

    list_img.value = items.map(item => ({
      name: item.name,
      src: `data:image/jpeg;base64,${item.img}`
    }));
  } catch (error) {
    console.error("Ошибка при загрузке картинок:", error);
  } finally {
    loading.value = false;
  }
};

const handleLogout = async () => {
  try {
    await api.delete("/auth/logout/");
  } catch (error) {
    console.log('Сессия на сервере уже была недействительна:', error);
  } finally {
    await router.push("/login");
  }
};

const shareUrl = ref('');
const isShareModalOpen = ref(false);
const isCopied = ref(false);

const handleShare = (name) => {
  const clear_name = name.split('.').slice(0, -1).join('.');
  shareUrl.value = "http://localhost:8000/api/image/s/" + clear_name;
  isCopied.value = false; // Сбрасываем статус копирования при открытии
  isShareModalOpen.value = true;
};

const copyUrl = async () => {
  if (!shareUrl.value) return;

  try {
    await navigator.clipboard.writeText(shareUrl.value);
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
    await api.delete("/image/delete/", { params: { name } });
    list_img.value = list_img.value.filter(image => image.name !== name);
    console.log("Удалена картинка:", name);
  } catch (error) {
    console.error("Ошибка при удалении:", error);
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

.btn:hover {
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

.gallery {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
  padding: 16px;
}

.status-msg {
  grid-column: 1 / -1;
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
  background: linear-gradient(to top, rgba(0, 0, 0, 0.65) 0%, rgba(0, 0, 0, 0) 60%);
  display: flex;
  align-items: flex-end;
  justify-content: center;
  gap: 8px;
  padding: 12px;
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
  padding: 8px 14px;
  font-size: 13px;
  font-weight: 500;
  border-radius: 6px;
  transition: background-color 0.2s, transform 0.1s;
}

.card-btn:active {
  transform: scale(0.96);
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

/* Стили модального окна */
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
  min-height: 80px;
}

/* Анимация */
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
  font-size: 14px;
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
</style>