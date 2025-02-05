<template>
  <div class="user-header w-full flex justify-end px-10 py-2" >
    <span v-if="coreStore.user">Logged in as: {{ coreStore.user.username }} ({{ coreStore.user.email }})</span>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

const coreStore = useCoreStore()

onMounted(async () => {
  await coreStore.fetchUser()
})
</script>

<style scoped>
</style>
