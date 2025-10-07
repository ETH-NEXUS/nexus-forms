<template>
  <div class="card">
    <Toast />
    <p class="mb-2 text-sm text-gray-300">
      Allowed extensions:
      {{ getAllowedExtensionsDisplay() }}
    </p>
    <FileUpload
      name="files"
      :multiple="false"
      :accept="getAllowedExtensionsAccept()"
      :maxFileSize="1000000"
      customUpload
      :auto="false"
      @select="onSelectedFiles"
      class="w-full"
    >
      <template #header="{ chooseCallback, clearCallback, files: fuFiles }">
        <div class="flex flex-wrap items-center justify-start gap-2">
          <Button @click="chooseCallback()" icon="pi pi-cloud-upload text-gray-100" rounded outlined severity="secondary" />
          <Button
            @click="() => { clearCallback(); onClearFiles(); }"
            icon="pi pi-times"
            rounded
            outlined
            severity="danger"
            :disabled="!fuFiles || fuFiles.length === 0"
          />
        </div>
      </template>

      <template #content>
        <div class="flex flex-col gap-2 pt-4 " v-if="files.length > 0">
          <h5>Selected Files</h5>
          <div class="flex flex-wrap gap-4">
            <div
              v-for="(file, index) in files"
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
        <div class="flex flex-col items-center justify-center opacity-40 bg-transparent">
          <i class="pi pi-cloud-upload rounded-full border-2 p-8 text-4xl  text-gray-100" />
          <p class="mb-0 mt-6 text-gray-100">Drag and drop files</p>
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

const files = ref<FileWithObjectURL[]>([]);

// Define an interface for our extended File type that includes objectURL
interface FileWithObjectURL extends File {
  objectURL?: string;
}

const onSelectedFiles = (event: { files: FileWithObjectURL[] }) => {
  // Derive allowed lists
  const allowed = Array.isArray(props.fieldData?.allowedFileTypes)
    ? (props.fieldData!.allowedFileTypes as string[])
    : null;

  let candidateFiles: FileWithObjectURL[] = event.files;

  if (allowed && allowed.length) {
    const allowedExts = allowed
      .map((t) => (t === 'application/x-ssh-key' ? '.pub' : t))
      .filter((t) => t.startsWith('.'))
      .map((t) => t.toLowerCase());

    const allowedMimes = allowed
      .filter((t) => t.includes('/'))
      .map((t) => t.toLowerCase());

    const [valid, invalid] = candidateFiles.reduce<[
      FileWithObjectURL[],
      FileWithObjectURL[]
    ]>((acc, f) => {
      const ext = '.' + (f.name.split('.').pop() || '').toLowerCase();
      const type = (f.type || '').toLowerCase();

      const isExtAllowed = allowedExts.includes(ext);
      const isMimeAllowed = allowedMimes.includes(type);

      if (isExtAllowed || isMimeAllowed) acc[0].push(f);
      else acc[1].push(f);
      return acc;
    }, [[], []]);

    if (invalid.length) {
      toast.add({
        severity: 'warn',
        summary: 'Invalid file type',
        detail: `Only ${getAllowedExtensionsDisplay()} allowed. Removed: ${invalid
          .map((f) => f.name)
          .join(', ')}`,
        life: 5000,
      });
    }

    candidateFiles = valid;
  }

  // Normalize .pub files to a consistent MIME type for downstream handling
  const processedFiles = candidateFiles.map((file: FileWithObjectURL) => {
    if (file.name.toLowerCase().endsWith('.pub')) {
      const modifiedFile = new File([file], file.name, {
        type: 'application/x-ssh-key',
      }) as FileWithObjectURL;
      modifiedFile.objectURL = file.objectURL;
      return modifiedFile;
    }
    return file;
  });

  files.value = processedFiles;
  emit('update:modelValue', processedFiles);
};

const onClearFiles = () => {
  files.value = [];
  emit('update:modelValue', []);
};

watch(
  () => props.modelValue,
  (newVal) => {
    files.value = newVal as FileWithObjectURL[];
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

// Convert MIME type to file extension
const convertTypeToExtension = (type: string): string => {
  if (!type) return '';
  if (type === 'application/x-ssh-key') return '.pub';
  if (type.startsWith('.')) return type.toLowerCase();
  if (type.includes('/')) return '.' + type.split('/')[1];
  return type.startsWith('.') ? type.toLowerCase() : `.${type.toLowerCase()}`;
};

// Get formatted display of allowed extensions
const getAllowedExtensionsDisplay = (): string => {
  if (!Array.isArray(props.fieldData?.allowedFileTypes) || props.fieldData?.allowedFileTypes.length === 0) {
    return 'Any file type';
  }
  return props.fieldData.allowedFileTypes
    .map((type: string) => convertTypeToExtension(type))
    .join(', ');
};

// Get formatted accept attribute value
const getAllowedExtensionsAccept = (): string | undefined => {
  if (!Array.isArray(props.fieldData?.allowedFileTypes)) {
    return undefined;
  }
  return props.fieldData.allowedFileTypes
    .map((type: string) => {
      if (type === 'application/x-ssh-key') return convertTypeToExtension(type);
      if (type.startsWith('.')) return type.toLowerCase();
      return type;
    })
    .join(',');
};
</script>

<style scoped>
.card {

  padding-right: 1rem;
border: 1px solid #cbd5e1;
  border-radius: 0.5rem;
  background: linear-gradient(120deg, #1a4973 40%, #496da8 80%, #70a0de 100%);

}

.bg-gradient {
  background: linear-gradient(120deg, #1a4973 40%, #496da8 80%, #70a0de 100%);
}

.p-fileupload {
  background: transparent;
  border: none;
}


</style>
