import { ErrorHandler, type AppError } from '~/types/errors';
import { type User } from '~/types/api';

export const useCoreStore = defineStore('coreStore', {
  state: () => ({
    isDarkMode: false,
    user: null,
    loading: false,
    error: null,
  }) as {
    isDarkMode: boolean;
    user: User | null;
    loading: boolean;
    error: AppError | null;
  },
  actions: {
    setDarkMode(isDarkMode: boolean) {
      this.isDarkMode = isDarkMode;
      document.documentElement.classList.toggle('dark', isDarkMode);
    },

    clearError() {
      this.error = null;
    },

    async fetchUser() {
      this.loading = true;
      this.error = null;

      try {
        const { data, error } = await useAPI(`users/me/`, { method: 'GET' });
        
        if (error.value) {
          this.error = ErrorHandler.parseApiError(error.value);
          this.user = null;
          throw new Error(this.error.message);
        } else {
          this.user = data.value as User;
        }
      } catch (err: any) {
        // If error is not already parsed, parse it
        if (!this.error) {
          this.error = ErrorHandler.parseApiError(err);
        }
        this.user = null;
        // Don't re-throw authentication errors - just set user to null
        if (this.error.code !== 401 && this.error.code !== 403) {
          throw this.error;
        }
      } finally {
        this.loading = false;
      }
    },
  },
  getters: {
    isAuthenticated: (state) => !!state.user,
    isAdmin: (state) => state.user?.is_staff || false,
  }
});
