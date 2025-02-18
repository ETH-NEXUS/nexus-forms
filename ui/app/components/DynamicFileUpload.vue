<template>
  <div class="card">
    <Toast />
    <p class="mb-2 text-sm text-gray-600">
      Allowed extensions:
      {{
        fieldData?.allowedFileTypes
          ?.map((type: string) => {
            if (type === 'application/x-ssh-key') return '.pub';
            return '.' + type.split('/')[1];
          })
          .join(', ') || 'Any file type'
      }}
    </p>
    <FileUpload
      name="files"
      :multiple="false"
      :accept="Array.isArray(fieldData?.allowedFileTypes) ? fieldData?.allowedFileTypes.join(',') : undefined"
      :maxFileSize="1000000"
      customUpload
      :auto="false"
      @select="onSelectedFiles"
    >
      <template #header="{ chooseCallback, clearCallback, files: fuFiles }">
        <div class="flex flex-wrap items-center justify-start gap-2">
          <Button @click="chooseCallback()" icon="pi pi-cloud-upload" rounded outlined severity="secondary" />
          <Button
            @click="clearCallback()"
            icon="pi pi-times"
            rounded
            outlined
            severity="danger"
            :disabled="!fuFiles || fuFiles.length === 0"
          />
        </div>
      </template>

      <template #content="{ files: fuFiles }">
        <div class="flex flex-col gap-2 pt-4" v-if="fuFiles && fuFiles.length > 0">
          <h5>Selected Files</h5>
          <div class="flex flex-wrap gap-4">
            <div
              v-for="(file, index) in fuFiles"
              :key="file.name + file.type + file.size"
              class="flex flex-col items-center gap-2 rounded border p-4"
            >
              <div>
                <img role="presentation" :alt="file.name" :src="file.objectURL" width="100" height="50" />
              </div>
              <span class="font-semibold">{{ file.name }}</span>
              <div>{{ formatSize(file.size) }}</div>
            </div>
          </div>
        </div>
      </template>

      <template #empty>
        <div class="flex flex-col items-center justify-center opacity-40">
          <i class="pi pi-cloud-upload rounded-full border-2 p-8 text-4xl text-muted-color" />
          <p class="mb-0 mt-6">Drag and drop files</p>
        </div>
      </template>
    </FileUpload>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue';
import { defineProps, defineEmits } from 'vue';
import { useToast } from 'primevue/usetoast';
import FileUpload from 'primevue/fileupload';
import Button from 'primevue/button';
import Toast from 'primevue/toast';

const props = defineProps({
  modelValue: {
    type: Array,
    default: () => [],
  },
  fieldData: {
    type: Object,
    required: false,
  },
});
const emit = defineEmits(['update:modelValue']);

const toast = useToast();

const files = ref([]);

const onSelectedFiles = (event) => {
  files.value = event.files;
  emit('update:modelValue', event.files);
};

watch(
  () => props.modelValue,
  (newVal) => {
    files.value = newVal;
  },
);

// Utility: Format file sizes for display.
const formatSize = (bytes: number) => {
  const k = 1024;
  const dm = 2;
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
  if (bytes === 0) return '0 B';
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
};
</script>

<style scoped>
.card {
  padding: 1rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.5rem;
}
</style>
