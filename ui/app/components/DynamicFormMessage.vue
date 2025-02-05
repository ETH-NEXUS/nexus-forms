<template>
  <div class="dynamic-form-message mt-1">
    <div v-for="(err, index) in errors" :key="index" class="text-red-500 text-sm">
      {{ err.message }}
    </div>
  </div>
</template>

<script setup lang="ts">
const props = defineProps({
  errors: {
    type: Array,
    default: () => []
  }
});
</script>
