<script lang="ts" setup>
import {computed, onMounted, reactive, ref} from 'vue';
import {useRoute} from 'vue-router';
import {z} from 'zod';
import {useFormStore} from '~/stores/form';
import {useToast} from 'primevue/usetoast';

const coreStore = useCoreStore();
const formStore = useFormStore();
const route = useRoute();
const toast = useToast();

const slug = route.params.slug as string;
const loading = ref(false);
const submissionSuccess = ref(false);
const initializing = ref(true);
const retryCount = ref(0);
const maxRetries = 3;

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
        return z.string().min(1, {message: 'This field is required.'});
      case 'multiple_select':
        return z.array(z.string()).min(1, {message: 'Please select at least one option.'});
      case 'file':
        return z.array(z.any()).min(1, {message: 'Please upload a file.'});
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

const initializeForm = async () => {
  try {
    // First ensure user is loaded
    if (!coreStore.user && !coreStore.loading) {
      await coreStore.fetchUser();
    }

    // Clear any previous form errors
    formStore.clearError();

    // Fetch the form
    await formStore.fetchForm(slug);

    // Setup form fields if form was loaded successfully
    if (formStore.form?.questions) {
      // Clear existing fields
      Object.keys(fields).forEach(key => delete fields[key]);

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
    // Error is already handled by the store and stored in formStore.error
    console.error('Failed to initialize form:', error);
  } finally {
    initializing.value = false;
  }
};

const retryInitialization = async () => {
  if (retryCount.value < maxRetries) {
    retryCount.value++;
    initializing.value = true;
    await initializeForm();
  }
};

const onFormSubmit = async ({valid, values}: { valid: boolean; values: Record<string, any> }) => {
  if (valid) {
    loading.value = true;
    formStore.clearError();

    try {
      await formStore.submitAnswers(slug, values);
      submissionSuccess.value = true;
      toast.add({
        severity: 'success',
        summary: 'Success',
        detail: 'Form submitted successfully!'
      });
    } catch (error: any) {
      toast.add({
        severity: 'error',
        summary: 'Submission Failed',
        detail: formStore.error?.message || 'Failed to submit form. Please try again.'
      });
    } finally {
      loading.value = false;
    }
  } else {
    toast.add({
      severity: 'error',
      summary: 'Validation Error',
      detail: 'Please fill in all required fields correctly.'
    });
  }
};

// Computed properties for different states
const isUserLoading = computed(() => coreStore.loading);
const isFormLoading = computed(() => formStore.loading || initializing.value);
const hasUserError = computed(() => !!coreStore.error);
const hasFormError = computed(() => !!formStore.error);
const isUserAuthenticated = computed(() => coreStore.isAuthenticated);
const isUserAdmin = computed(() => coreStore.isAdmin);

onMounted(async () => {
  await initializeForm();
});
</script>

<template>
  <div class="page-container">
    <section class="relative pb-40 overflow-hidden bg" x-data="{ mobileNavOpen: false }">
      <nav class="relative py-8 px-4 lg:px-10 z-10">
        <div class="flex justify-between items-center">
          <a class="text-xl text-white font-semibold" href="https://www.nexus.ethz.ch/">
            <img alt="" class="h-7" src="/assets/nexus_weiss.png" width="auto"/>
          </a>
        </div>
      </nav>
      <div class="dna flex items-center justify-center">
        <!--        The dna spiral animation -->
        <div id="dna">
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
          <div></div>
        </div>
        <!--                End of dna spiral animation-->
      </div>
      <img alt=""
           class="hidden lg:block absolute bottom-0 right-0 lg:w-3/5 h-screen -mr-28 object-cover clip-path-left"
           src="/assets/dna.jpeg"/>
      <div class="relative z-10 container px-4 mx-auto">
        <div class="max-w-4xl pt-20">
          <p class="max-w-3xl text-3xl uppercase text-blue-400 font-bold">Empowering medical research collaboration</p>
          <h2 class="mt-16 mb-8 text-5xl lg:text-7xl text-white font-bold opacity-90">NEXUS onboarding form</h2>
        </div>
      </div>
    </section>

    <!-- Loading state -->
    <div v-if="isUserLoading || isFormLoading" class="mx-auto my-5 max-w-2xl rounded-lg bg-white p-6 text-center shadow-md">
      <div class="flex items-center justify-center space-x-2">
        <div class="animate-spin h-5 w-5 border-2 border-blue-600 border-t-transparent rounded-full"></div>
        <span class="text-gray-600">Loading...</span>
      </div>
    </div>

    <!-- User authentication error -->
    <ErrorDisplay
        v-else-if="hasUserError"
        :error="coreStore.error"
        @retry="coreStore.fetchUser()"
    />

    <!-- User not authenticated -->
    <div v-else-if="!isUserAuthenticated" class="mx-auto my-5 max-w-2xl rounded-lg bg-white p-6 text-center shadow-md">
      <div class="flex items-center justify-center mb-4">
        <i class="pi pi-sign-in text-3xl text-orange-500 mr-3"></i>
        <h3 class="text-lg font-semibold text-gray-800">Authentication Required</h3>
      </div>
      <p class="text-gray-700 mb-4">Please use the invite link to access this form.</p>
      <div class="p-3 bg-blue-50 border-l-4 border-blue-400">
        <p class="text-sm text-blue-700">
          <i class="pi pi-info-circle mr-1"></i>
          Each form invitation is personalized and contains authentication credentials.
        </p>
      </div>
    </div>

    <!-- Form error -->
    <ErrorDisplay
        v-else-if="hasFormError"
        :error="formStore.error"
        @retry="retryInitialization()"
    />

    <!-- Form content -->
    <section v-else-if="formStore.form" class="absolute bg-form pb-40">
      <div class="max-w-2xl mx-auto -mt-20 p-8 bg-white rounded-2xl shadow-xl relative z-30 form">
        <div>
          <Toast/>
          <!-- Form header -->
          <div v-if="formStore.form" class="mb-5">
            <h1 class="uppercase text-blue-50 font-semibold tracking-widest mb-10 text-center">
              {{ formStore.form.title }}</h1>
            <div v-if="formStore.form.introduction" class="mb-6 text-gray-400 form-introduction"
                 v-html="processedIntroduction"></div>
            <span class="text-sm text-gray-400"><span class="ml-1 text-red-500">*</span> = Required fields</span>
          </div>
          <div v-if="submissionSuccess" class="rounded bg-green-100 p-4 text-green-800">Your submission was
            successful!
          </div>

          <!-- Dynamic form -->
          <DynamicForm v-if="!submissionSuccess && Object.keys(fields).length" :fields="fields"
                       @submit="onFormSubmit">
            <template #submit>
              <DynamicFormSubmit :loading="loading" class="mt-6" label="Submit"/>
            </template>
          </DynamicForm>
        </div>
      </div>
    </section>


  </div>
</template>

<style>


.form {
  background: linear-gradient(120deg, #1f4f7a 40%, #496da8 80%, #70a0de 100%);
  opacity: 0.77;
}

.user-not-found-card {
  left: 50%;
  top: 500px;
  z-index: 1000;
  transform: translateX(-50%)
}

.page-container {
  min-height: 100vh;
  position: relative;
  display: flex;
  flex-direction: column;
  background-color: #1B3954;

  padding-bottom: 200px;

}

.bg-form {
  background-color: #1B3954;
  left: 50%;
  top: 500px;
  z-index: 1000;
  transform: translateX(-50%);
  width: 100%;
  margin-bottom: 20px;
}


.stroke {
  -webkit-text-stroke: 2px #fff;
  text-stroke: 2px #fff;
  color: transparent;
}

/*  image clipping for the  cut-off */
.clip-path-left {
  clip-path: polygon(20% 0, 100% 0, 100% 100%, 0 100%);
}

/* Card and intro styles (from before): */
.max-w-2xl {
  max-width: 800px;
}

.form-introduction a {
  color: #3b82f6;
  text-decoration: underline;
  font-weight: 500;
  transition: color 0.2s ease;
}

.form-introduction a:hover {
  color: #2563eb;
}

.form-introduction a:visited {
  color: #7c3aed;
}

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

.form-introduction h1, .form-introduction h2, .form-introduction h3,
.form-introduction h4, .form-introduction h5, .form-introduction h6 {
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

.form-introduction p {
  margin-bottom: 0.75rem;
}

.form-introduction blockquote {
  border-left: 4px solid #e5e7eb;
  padding-left: 1rem;
  margin-left: 0;
  margin-right: 0;
  font-style: italic;
  color: #4b5563;
}

.form-introduction pre {
  background-color: #f3f4f6;
  border-radius: 0.375rem;
  padding: 1rem;
  overflow-x: auto;
  margin: 0.75rem 0;
}

.form-introduction code {
  background-color: #f3f4f6;
  border-radius: 0.25rem;
  padding: 0.125rem 0.25rem;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.875em;
}

.form-introduction table {
  border-collapse: collapse;
  width: 100%;
  margin: 0.75rem 0;
}

.form-introduction th, .form-introduction td {
  border: 1px solid #e5e7eb;
  padding: 0.5rem;
  text-align: left;
}

.form-introduction th {
  background-color: #f9fafb;
  font-weight: 600;
}

.form-introduction hr {
  border: 0;
  border-top: 1px solid #e5e7eb;
  margin: 1.5rem 0;
}


/* DNA Spiral Animation Styles */


#dna {
  position: absolute;
  top: 25%;
  left: 20%;
  width: 900px;
  height: 100px;
  perspective: 500px;
  z-index: 1;
  pointer-events: none;
  opacity: 0.3;
}

#dna div {
  position: relative;
  top: 50%;
  left: 60px;
  width: 2px;
  height: 160px;
  margin-top: -80px;
  background-color: rgba(255, 255, 255, 0.1);
  float: left;
  transform-style: preserve-3d;
  margin-left: 20px;
  animation: rotation 4s linear infinite;
}

#dna div::before,
#dna div::after {
  content: "";
  position: absolute;
  left: -4px;
  right: -4px;
  height: 10px;
  background-color: white;
  border-radius: 5px;
  animation: rotation 4s linear infinite reverse;
  z-index: 1;
}

#dna div::before {
  top: -10px;
}

#dna div::after {
  bottom: -10px;
}

/* Animation keyframes */
@keyframes rotation {
  from {
    transform: rotateX(0deg);
  }
  to {
    transform: rotateX(359deg);
  }
}

/* Stagger the animation for each div using nth-child */
/* Every therd div is green */

#dna div:nth-child(3n) {
  background-color: #88eca0; /* Green */
}

#dna div:nth-child(7n) {
  background-color: #e8d450; /* Green */
}


#dna div:nth-child(1) {
  animation-delay: -4.35s;
}

#dna div:nth-child(2) {
  animation-delay: -4.2s;
}

#dna div:nth-child(3) {
  animation-delay: -4.05s;
}

#dna div:nth-child(4) {
  animation-delay: -3.9s;
}

#dna div:nth-child(5) {
  animation-delay: -3.75s;
}

#dna div:nth-child(6) {
  animation-delay: -3.6s;
}

#dna div:nth-child(7) {
  animation-delay: -3.45s;
}

#dna div:nth-child(8) {
  animation-delay: -3.3s;
}

#dna div:nth-child(9) {
  animation-delay: -3.15s;
}

#dna div:nth-child(10) {
  animation-delay: -3s;
}

#dna div:nth-child(11) {
  animation-delay: -2.85s;
}

#dna div:nth-child(12) {
  animation-delay: -2.7s;
}

#dna div:nth-child(13) {
  animation-delay: -2.55s;
}

#dna div:nth-child(14) {
  animation-delay: -2.4s;
}

#dna div:nth-child(15) {
  animation-delay: -2.25s;
}

#dna div:nth-child(16) {
  animation-delay: -2.1s;
}

#dna div:nth-child(17) {
  animation-delay: -1.95s;
}

#dna div:nth-child(18) {
  animation-delay: -1.8s;
}

#dna div:nth-child(19) {
  animation-delay: -1.65s;
}

#dna div:nth-child(20) {
  animation-delay: -1.5s;
}

#dna div:nth-child(21) {
  animation-delay: -1.35s;
}

#dna div:nth-child(22) {
  animation-delay: -1.2s;
}

#dna div:nth-child(23) {
  animation-delay: -1.05s;
}

#dna div:nth-child(24) {
  animation-delay: -0.9s;
}

#dna div:nth-child(25) {
  animation-delay: -0.75s;
}

#dna div:nth-child(26) {
  animation-delay: -0.6s;
}

#dna div:nth-child(27) {
  animation-delay: -0.45s;
}

#dna div:nth-child(28) {
  animation-delay: -0.3s;
}

#dna div:nth-child(29) {
  animation-delay: -0.15s;
}

#dna div:nth-child(30) {
  animation-delay: 0s;
}

#dna div:nth-child(1)::before,
#dna div:nth-child(1)::after {
  animation-delay: -4.35s;
}

#dna div:nth-child(2)::before,
#dna div:nth-child(2)::after {
  animation-delay: -4.2s;
}

#dna div:nth-child(3)::before,
#dna div:nth-child(3)::after {
  animation-delay: -4.05s;
}

#dna div:nth-child(4)::before,
#dna div:nth-child(4)::after {
  animation-delay: -3.9s;
}

#dna div:nth-child(5)::before,
#dna div:nth-child(5)::after {
  animation-delay: -3.75s;
}

#dna div:nth-child(6)::before,
#dna div:nth-child(6)::after {
  animation-delay: -3.6s;
}

#dna div:nth-child(7)::before,
#dna div:nth-child(7)::after {
  animation-delay: -3.45s;
}

#dna div:nth-child(8)::before,
#dna div:nth-child(8)::after {
  animation-delay: -3.3s;
}

#dna div:nth-child(9)::before,
#dna div:nth-child(9)::after {
  animation-delay: -3.15s;
}

#dna div:nth-child(10)::before,
#dna div:nth-child(10)::after {
  animation-delay: -3s;
}

#dna div:nth-child(11)::before,
#dna div:nth-child(11)::after {
  animation-delay: -2.85s;
}

#dna div:nth-child(12)::before,
#dna div:nth-child(12)::after {
  animation-delay: -2.7s;
}

#dna div:nth-child(13)::before,
#dna div:nth-child(13)::after {
  animation-delay: -2.55s;
}

#dna div:nth-child(14)::before,
#dna div:nth-child(14)::after {
  animation-delay: -2.4s;
}

#dna div:nth-child(15)::before,
#dna div:nth-child(15)::after {
  animation-delay: -2.25s;
}

#dna div:nth-child(16)::before,
#dna div:nth-child(16)::after {
  animation-delay: -2.1s;
}

#dna div:nth-child(17)::before,
#dna div:nth-child(17)::after {
  animation-delay: -1.95s;
}

#dna div:nth-child(18)::before,
#dna div:nth-child(18)::after {
  animation-delay: -1.8s;
}

#dna div:nth-child(19)::before,
#dna div:nth-child(19)::after {
  animation-delay: -1.65s;
}

#dna div:nth-child(20)::before,
#dna div:nth-child(20)::after {
  animation-delay: -1.5s;
}

#dna div:nth-child(21)::before,
#dna div:nth-child(21)::after {
  animation-delay: -1.35s;
}

#dna div:nth-child(22)::before,
#dna div:nth-child(22)::after {
  animation-delay: -1.2s;
}

#dna div:nth-child(23)::before,
#dna div:nth-child(23)::after {
  animation-delay: -1.05s;
}

#dna div:nth-child(24)::before,
#dna div:nth-child(24)::after {
  animation-delay: -0.9s;
}

#dna div:nth-child(25)::before,
#dna div:nth-child(25)::after {
  animation-delay: -0.75s;
}

#dna div:nth-child(26)::before,
#dna div:nth-child(26)::after {
  animation-delay: -0.6s;
}

#dna div:nth-child(27)::before,
#dna div:nth-child(27)::after {
  animation-delay: -0.45s;
}

#dna div:nth-child(28)::before,
#dna div:nth-child(28)::after {
  animation-delay: -0.3s;
}

#dna div:nth-child(29)::before,
#dna div:nth-child(29)::after {
  animation-delay: -0.15s;
}

#dna div:nth-child(30)::before,
#dna div:nth-child(30)::after {
  animation-delay: 0s;
}
</style>