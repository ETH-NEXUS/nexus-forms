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
          class="mb-6 text-gray-600 form-introduction"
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

<style>
.max-w-2xl {
  max-width: 800px;
}

/* Styling for markdown elements in form introduction */
/* Links */
.form-introduction a {
  color: #3b82f6; /* blue-500 */
  text-decoration: underline;
  font-weight: 500;
  transition: color 0.2s ease;
}

.form-introduction a:hover {
  color: #2563eb; /* blue-600 */
}

.form-introduction a:visited {
  color: #7c3aed; /* violet-600 */
}

/* Lists */
.form-introduction ul {
  list-style-type: disc;
  padding-left: 1.5rem;
  margin: 0.75rem 0;
}

.form-introduction ol {
  list-style-type: decimal;
  padding-left: 1.5rem;
  margin: 0.75rem 0;
}

.form-introduction li > ul,
.form-introduction li > ol {
  margin-top: 0.25rem;
  margin-bottom: 0.5rem;
}

/* Headings */
.form-introduction h1,
.form-introduction h2,
.form-introduction h3,
.form-introduction h4,
.form-introduction h5,
.form-introduction h6 {
  font-weight: 600;
  line-height: 1.25;
  margin-top: 1.5rem;
  margin-bottom: 0.75rem;
}

.form-introduction h1 {
  font-size: 1.5rem;
}

.form-introduction h2 {
  font-size: 1.25rem;
}

.form-introduction h3 {
  font-size: 1.125rem;
}

/* Paragraphs and spacing */
.form-introduction p {
  margin-bottom: 0.75rem;
}

/* Blockquotes */
.form-introduction blockquote {
  border-left: 4px solid #e5e7eb; /* gray-200 */
  padding-left: 1rem;
  margin-left: 0;
  margin-right: 0;
  font-style: italic;
  color: #4b5563; /* gray-600 */
}

/* Code blocks and inline code */
.form-introduction pre {
  background-color: #f3f4f6; /* gray-100 */
  border-radius: 0.375rem;
  padding: 1rem;
  overflow-x: auto;
  margin: 0.75rem 0;
}

.form-introduction code {
  background-color: #f3f4f6; /* gray-100 */
  border-radius: 0.25rem;
  padding: 0.125rem 0.25rem;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.875em;
}

/* Tables */
.form-introduction table {
  border-collapse: collapse;
  width: 100%;
  margin: 0.75rem 0;
}

.form-introduction th,
.form-introduction td {
  border: 1px solid #e5e7eb; /* gray-200 */
  padding: 0.5rem;
  text-align: left;
}

.form-introduction th {
  background-color: #f9fafb; /* gray-50 */
  font-weight: 600;
}

/* Horizontal rule */
.form-introduction hr {
  border: 0;
  border-top: 1px solid #e5e7eb; /* gray-200 */
  margin: 1.5rem 0;
}
</style>
