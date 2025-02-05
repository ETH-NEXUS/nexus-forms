import type { Form } from '~/interfaces/Form';

export const useFormStore = defineStore('form', {
  state: () =>
    ({
      form: null,
    }) as { form: Form | null },
  actions: {
    async fetchForm(slug: string) {
        const { data, error } = await useAPI(`forms/slug/${slug}`, { method: 'GET' });
        console.log(error);
      if (error.value) {
        throw new Error(error.data.detail || 'Failed to load form');
      } else {
        this.form = data;
      }
    },

    async submitAnswers(slug: string, values: Record<string, any>) {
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
        throw new Error(error.value.detail || 'Failed to submit form');
      }

    },
  },
});
