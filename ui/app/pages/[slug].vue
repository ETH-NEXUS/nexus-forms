<script lang="ts" setup>
import { onMounted, reactive, ref, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { z } from 'zod';
import { useFormStore } from '~/stores/form';
import { useToast } from 'primevue/usetoast';

const coreStore = useCoreStore();
const formStore = useFormStore();
const route = useRoute();
const router = useRouter();
const toast = useToast();

const slug = route.params.slug;
const loading = ref(false);
const submissionSuccess = ref(false);
const loadError = ref<string | null>(null);

// Process introduction to make links open in new tabs
const processedIntroduction = computed(() => {
  if (!formStore.form?.introduction_rendered) return '';
  
  // Simple string replacement to add target and rel attributes to all links
  return formStore.form.introduction_rendered.replace(
    /<a\s/g, 
    '<a target="_blank" rel="noopener noreferrer" '
  );
});

const fields = reactive<Record<string, any>>({});

// Helper: Create a basic Zod schema based on question type and required flag.
const createSchema = (question: any) => {
  if (question.required) {
    switch (question.type) {
      case 'string':
      case 'single_select':
        return z.string().min(1, { message: 'This field is required.' });
      case 'multiple_select':
        return z.array(z.string()).min(1, { message: 'Please select at least one option.' });
      case 'file':
        return z.array(z.any()).min(1, { message: 'Please upload a file.' });
      default:
        return z.any();
    }
  } else {
    switch (question.type) {
      case 'string':
      case 'single_select':
        return z.string().optional();
      case 'multiple_select':
        return z.array(z.string()).optional();
      case 'file':
        return z.array(z.any()).optional();
      default:
        return z.any();
    }
  }
};

// Helper: Map question type to a control type for the dynamic form.
const mapControlType = (question: any) => {
  switch (question.type) {
    case 'string':
      return 'InputText';
    case 'single_select':
      return 'Select';
    case 'multiple_select':
      return 'CheckboxGroup';
    case 'file':
      return 'DynamicFileUpload';
    default:
      return 'InputText';
  }
};

onMounted(async () => {
  try {
    await formStore.fetchForm(slug);

    if (formStore.form?.questions) {
      formStore.form.questions.forEach((question: any) => {
        const fieldDef: Record<string, any> = {
          groupId: `group_${question.id}`,
          label: question.label_rendered, // HTML for the label
          description: question.description_rendered, // HTML for the description
          required: question.required,
          position: question.position,
          defaultValue: question.type === 'multiple_select' || question.type === 'file' ? [] : '',
          as: mapControlType(question),
          allowedFileTypes: question.allowed_file_types,
          fluid: true,
          schema: createSchema(question),
        };
        if (question.metadata?.options) {
          fieldDef.options = question.metadata.options;
          fieldDef.optionLabel = 'label';
          fieldDef.optionValue = 'value';
        }
        fields[question.id] = fieldDef;
      });
    }
  } catch (error: any) {
    loadError.value = error.message || 'An error occurred while loading the form.';
    // toast.add({ severity: 'error', summary: 'Error', detail: loadError.value });
  }
});

const onFormSubmit = async ({ valid, values }: { valid: boolean; values: Record<string, any> }) => {
  if (valid) {
    loading.value = true;
    try {
      await formStore.submitAnswers(slug, values);
      submissionSuccess.value = true;
      //toast.add({ severity: 'success', summary: 'Success', detail: 'Form submitted successfully!' });
    } catch (error: any) {
      //toast.add({ severity: 'error', summary: 'Error', detail: error.message });
    } finally {
      loading.value = false;
    }
  } else {
    toast.add({ severity: 'error', summary: 'Error', detail: 'Please fill in all required fields.' });
  }
};
</script>

<template>
  <UserHeader />
  <div v-if="!coreStore.user" class="mx-auto my-5 max-w-2xl rounded-lg bg-white p-6 text-center shadow-md">
    <p class="text-lg text-red-600">Please use the invite link to access this form</p>
  </div>
  <div v-else class="mx-auto my-5 max-w-2xl rounded-lg bg-white p-6 shadow-md">
    <Toast />

    <!-- Show an error message if the form could not be loaded -->
    <div v-if="loadError" class="mb-4 rounded bg-red-100 p-4 text-red-800">
      {{ loadError }}
    </div>

    <!-- Otherwise, display the form content -->
    <div v-else>
      <div v-if="formStore.form" class="mb-5">
        <h1 class="mb-4 text-2xl font-bold text-gray-800">{{ formStore.form.title }}</h1>
        <div
          v-if="formStore.form.introduction"
          class="mb-6 text-gray-600"
          v-html="processedIntroduction"
        ></div>
        <span class="text-sm text-gray-600"><span class="ml-1 text-red-500">*</span> = Required fields</span>
      </div>

      <!-- Show a success message if the submission was successful -->
      <div v-if="submissionSuccess" class="rounded bg-green-100 p-4 text-green-800">
        Your submission was successful!
      </div>

      <!-- Only show the dynamic form if there’s no submission success -->
      <DynamicForm v-if="!submissionSuccess && Object.keys(fields).length" :fields="fields" @submit="onFormSubmit">
        <template #submit>
          <DynamicFormSubmit :loading="loading" class="mt-6" label="Submit" />
        </template>
      </DynamicForm>
    </div>
  </div>
</template>

<style scoped>
.max-w-2xl {
  max-width: 800px;
}
</style>
