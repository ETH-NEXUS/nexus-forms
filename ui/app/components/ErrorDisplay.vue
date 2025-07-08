<template>
  <div v-if="error" class="max-w-2xl mx-auto -mt-20 p-8 bg-white rounded-2xl shadow-xl relative z-30 form">
    <!-- Error icon and title -->
    <div class="flex items-center mb-4">
      <i :class="getErrorIcon()" class="text-2xl mr-3"></i>
      <h1 class="text-lg uppercase text-blue-50 font-semibold tracking-widest text-center">{{ getErrorTitle() }}</h1>
    </div>

    <!-- Error message -->
    <div class="mb-4">
      <p class="mb-6 text-gray-400">{{ error.message }}</p>
      <p v-if="showDetails && error.details" class="text-sm text-gray-500">
        {{ error.details }}
      </p>
    </div>

    <!-- Additional helpful information based on error type -->
    <div v-if="getHelpMessage()" class="mt-4 p-3 bg-blue-50 border-l-4 border-blue-400">
      <p class="text-sm text-blue-700">
        <i class="pi pi-info-circle mr-1"></i>
        {{ getHelpMessage() }}
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import {ref} from 'vue';
import {useRouter} from 'vue-router';
import {type AppError, ErrorType} from '~/types/errors';

interface Props {
  error: AppError | null;
}

const props = defineProps<Props>();
const router = useRouter();
const showDetails = ref(false);

const getErrorIcon = () => {
  if (!props.error) return 'pi pi-exclamation-triangle text-yellow-500';

  switch (props.error.type) {
    case ErrorType.FORM_NOT_FOUND:
      return 'pi pi-search text-red-500';
    case ErrorType.ACCESS_DENIED:
      return 'pi pi-lock text-red-500';
    case ErrorType.NOT_AUTHENTICATED:
      return 'pi pi-sign-in text-orange-500';
    case ErrorType.NETWORK_ERROR:
      return 'pi pi-wifi text-red-500';
    case ErrorType.SUBMISSION_ERROR:
      return 'pi pi-send text-red-500';
    default:
      return 'pi pi-exclamation-triangle text-yellow-500';
  }
};

const getErrorTitle = () => {
  if (!props.error) return 'Error';

  switch (props.error.type) {
    case ErrorType.FORM_NOT_FOUND:
      return 'Form Not Found';
    case ErrorType.ACCESS_DENIED:
      return 'Access Denied';
    case ErrorType.NOT_AUTHENTICATED:
      return 'Authentication Required';
    case ErrorType.NETWORK_ERROR:
      return 'Connection Error';
    case ErrorType.SUBMISSION_ERROR:
      return 'Submission Failed';
    default:
      return 'Unexpected Error';
  }
};

const getHelpMessage = () => {
  if (!props.error) return '';

  switch (props.error.type) {
    case ErrorType.FORM_NOT_FOUND:
      return 'Double-check the form URL or contact the person who shared the link with you.';
    case ErrorType.ACCESS_DENIED:
      return 'Make sure you\'re using the invitation link provided to you. Each invitation is personalized and time-limited.';
    case ErrorType.NOT_AUTHENTICATED:
      return 'Click on your invitation link to be automatically logged in, or contact the form administrator if you need help.';
    case ErrorType.NETWORK_ERROR:
      return 'Check your internet connection and try refreshing the page. If the problem persists, the service might be temporarily unavailable.';
    default:
      return '';
  }
};
</script>

<style scoped>
/* Add any additional styling if needed */
</style>
