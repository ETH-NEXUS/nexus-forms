<script setup lang="ts">
import 'primeicons/primeicons.css'

const coreStore = useCoreStore();
const isDarkMode = useCookie('darkMode', { default: () => 'false' });

await callOnce(async () => {
  coreStore.setDarkMode(isDarkMode.value === 'true');
});

const updateDarkMode = () => {
  isDarkMode.value = coreStore.isDarkMode ? 'true' : 'false';
  coreStore.setDarkMode(coreStore.isDarkMode);
};
</script>

<template>
  <div>
    <!-- The dynamic Nuxt page rendering -->
    <NuxtPage />
  </div>
</template>
