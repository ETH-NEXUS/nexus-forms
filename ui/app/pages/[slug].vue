<script setup lang="ts">
import { reactive, ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { z } from 'zod'
import { useFormStore } from '~/stores/form'  // adjust the path if needed
import { useToast } from 'primevue/usetoast'  // adjust according to your toast implementation

const formStore = useFormStore()
const route = useRoute()
const router = useRouter()
const toast = useToast()

const slug = route.params.slug
const loading = ref(false)
const submissionSuccess = ref(false)
const loadError = ref<string | null>(null) // Variable to store loading errors

const fields = reactive<Record<string, any>>({})

// Helper: Create a basic Zod schema based on question type and required flag.
const createSchema = (question: any) => {
  if (question.required) {
    switch (question.type) {
      case 'string':
      case 'single_select':
        return z.string().min(1, { message: 'This field is required.' })
      case 'multiple_select':
        return z.array(z.string()).min(1, { message: 'Please select at least one option.' })
      case 'file':
        return z.array(z.any()).min(1, { message: 'Please upload a file.' })
      default:
        return z.any()
    }
  } else {
    switch (question.type) {
      case 'string':
      case 'single_select':
        return z.string().optional()
      case 'multiple_select':
        return z.array(z.string()).optional()
      case 'file':
        return z.array(z.any()).optional()
      default:
        return z.any()
    }
  }
}

// Helper: Map question type to a control type for the dynamic form.
const mapControlType = (question: any) => {
  switch (question.type) {
    case 'string':
      return 'InputText'
    case 'single_select':
      return 'Select'
    case 'multiple_select':
      return 'CheckboxGroup'
    case 'file':
      return 'DynamicFileUpload'
    default:
      return 'InputText'
  }
}

onMounted(async () => {
  try {
    await formStore.fetchForm(slug)

    if (formStore.form?.questions) {
      formStore.form.questions.forEach((question: any) => {
        const fieldDef: Record<string, any> = {
          groupId: `group_${question.id}`,
          label: question.label_rendered, // HTML for the label
          description: question.description_rendered, // HTML for the description
          required: question.required,
          defaultValue: (question.type === 'multiple_select' || question.type === 'file') ? [] : '',
          as: mapControlType(question),
          allowedFileTypes: question.allowed_file_types,
          fluid: true,
          schema: createSchema(question)
        }
        if (question.metadata?.options) {
          fieldDef.options = question.metadata.options
          fieldDef.optionLabel = 'label'
          fieldDef.optionValue = 'value'
        }
        fields[question.id] = fieldDef
      })
    }
  } catch (error: any) {
    loadError.value = error.message || 'An error occurred while loading the form.';
    // toast.add({ severity: 'error', summary: 'Error', detail: loadError.value });
  }
});

const onFormSubmit = async ({ valid, values }: { valid: boolean, values: Record<string, any> }) => {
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
  <div class="max-w-2xl mx-auto my-5 p-6 bg-white shadow-md rounded-lg">
    <Toast />

    <!-- Show an error message if the form could not be loaded -->
    <div v-if="loadError" class="p-4 bg-red-100 text-red-800 rounded mb-4">
      {{ loadError }}
    </div>

    <!-- Otherwise, display the form content -->
    <div v-else>
      <div v-if="formStore.form" class="mb-5">
        <h1 class="text-2xl font-bold text-gray-800 mb-4">{{ formStore.form.title }}</h1>
        <div
          v-if="formStore.form.introduction"
          v-html="formStore.form.introduction_rendered"
          class="text-gray-600 mb-6"
        ></div>
        <span class="text-gray-600 text-sm"><span class="text-red-500 ml-1">*</span> = Required fields</span>
      </div>

      <!-- Show a success message if the submission was successful -->
      <div v-if="submissionSuccess" class="p-4 bg-green-100 text-green-800 rounded">
        Your submission was successful!
      </div>

      <!-- Only show the dynamic form if there’s no submission success -->
      <DynamicForm
        v-if="!submissionSuccess && Object.keys(fields).length"
        :fields="fields"
        @submit="onFormSubmit"
      >
        <template #submit>
          <DynamicFormSubmit :loading="loading" label="Submit" class="mt-6" />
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
