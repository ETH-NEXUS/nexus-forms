import type { Form } from '~/interfaces/Form';
import { ErrorHandler, type AppError } from '~/types/errors';

export const useFormStore = defineStore('form', {
  state: () =>
    ({
      form: null,
      loading: false,
      error: null,
    }) as { 
      form: Form | null;
      loading: boolean;
      error: AppError | null;
    },
  actions: {
    clearError() {
      this.error = null;
    },

    async fetchForm(slug: string) {
      this.loading = true;
      this.error = null;
      
      try {
        const { data, error } = await useAPI(`forms/slug/${slug}`, { method: 'GET' });
        
        if (error.value) {
          this.error = ErrorHandler.parseApiError(error.value);
          throw new Error(this.error.message);
        } else {
          this.form = data.value;
        }
      } catch (err: any) {
        // If error is not already parsed, parse it
        if (!this.error) {
          this.error = ErrorHandler.parseApiError(err);
        }
        throw this.error;
      } finally {
        this.loading = false;
      }
    },

    async submitAnswers(slug: string, values: Record<string, any>) {
      this.loading = true;
      this.error = null;

      try {
        const formData = new FormData();
        formData.append("form", String(this.form?.id));

        const answersArray: any[] = [];

        Object.entries(values).forEach(([questionId, answerValue]) => {
          if (Array.isArray(answerValue) && answerValue.length > 0 && answerValue[0] instanceof File) {
            answerValue.forEach((file) => {
              formData.append(`files.${questionId}`, file);
            });
            answersArray.push({ question: parseInt(questionId), value: "" }); // Empty string to indicate that the answer is a file
          } else {
            answersArray.push({ question: parseInt(questionId), value: answerValue });
          }
        });

        formData.append("answers", JSON.stringify(answersArray));

        const csrfToken = useCookie('csrftoken').value;
        const { data, error } = await useAPI(`submission/`, {
          method: 'POST',
          body: formData,
          headers: {
            'X-CSRFToken': csrfToken || '', // CSRF protection
          },
          credentials: 'include',
          throwOnError: true,
        });

        if (error.value) {
          this.error = ErrorHandler.parseApiError(error.value);
          throw new Error(this.error.message);
        }

        return data.value;
      } catch (err: any) {
        // If error is not already parsed, parse it
        if (!this.error) {
          this.error = ErrorHandler.parseApiError(err);
        }
        throw this.error;
      } finally {
        this.loading = false;
      }
    },
  },
});
