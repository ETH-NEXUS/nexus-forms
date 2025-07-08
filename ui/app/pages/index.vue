<script setup lang="ts">
import { onMounted } from 'vue';

const coreStore = useCoreStore();

onMounted(async () => {
  await coreStore.fetchUser();
});
</script>

<template>
</template>

<style scoped>

</style>