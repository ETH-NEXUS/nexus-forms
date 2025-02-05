export const useCoreStore = defineStore('coreStore', {
  state: () => ({
    isDarkMode: false,
    user: null,
  }),
  actions: {
    setDarkMode(isDarkMode: boolean) {
      this.isDarkMode = isDarkMode;
      document.documentElement.classList.toggle('dark', isDarkMode);
    },
    async fetchUser() {
      try {
        const { data } = await useAPI(`users/me/`, { method: 'GET' });
        this.user = data;
      } catch (error) {
        throw new Error('Failed to load user');
      }
    },
  },
});
