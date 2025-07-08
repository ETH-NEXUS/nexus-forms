<template>
  <div class="user-header flex w-full justify-end px-10 py-2 text-sm">
    <span v-if="coreStore.user">Logged in as: {{ coreStore.user.username }} ({{ coreStore.user.email }})</span>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';

const coreStore = useCoreStore();

onMounted(async () => {
  await coreStore.fetchUser();
});
</script>

<style scoped>

.user-header {
  background-color: transparent;
  position: fixed;
  top: 10px;
  right: 0;
  z-index: 1000;
  color: white;

}


</style>
