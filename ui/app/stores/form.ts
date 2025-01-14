export const useFormStore = defineStore('form', {
  state: () => ({
    form: null,
  }),
  actions: {
    async fetchForm(slug: string) {
      try {
        const { data } = await useAPI(`forms/${slug}`, { method: 'GET' });
        this.form = data;
      } catch (error) {
        throw new Error('Failed to load form');
      }
    },
    async submitAnswers(slug: string, answers) {
      try {
        // await axios.post(`/api/forms/${slug}/submit/`, { answers });
      } catch (error) {
        throw new Error('Failed to submit form');
      }
    },
  },
});
