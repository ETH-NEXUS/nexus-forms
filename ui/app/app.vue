<script lang="ts" setup xmlns="http://www.w3.org/1999/html">
import 'primeicons/primeicons.css';

const coreStore = useCoreStore();
const isDarkMode = useCookie('darkMode', { default: () => 'false' });

await callOnce(async () => {
  // select favicon to match dark mode of the system
  // this is independent of the dark mode of the application
  const isSystemDark = usePreferredDark();
  const favicon = computed(() => (isSystemDark.value ? '/favicon/nexus_logo_dark_mode.png' : '/favicon/nexus_logo.png'));
  useFavicon(favicon, {
    rel: 'icon',
  });

  coreStore.setDarkMode(isDarkMode.value === 'true');
});

const updateDarkMode = () => {
  isDarkMode.value = coreStore.isDarkMode ? 'true' : 'false';
  coreStore.setDarkMode(coreStore.isDarkMode);
};

onMounted(async () => {
  await coreStore.fetchUser();
});
</script>

<template>
  <div>
    <!-- The dynamic Nuxt page rendering -->
    <NuxtPage />
  </div>
</template>
