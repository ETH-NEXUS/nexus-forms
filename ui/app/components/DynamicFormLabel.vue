<template>
  <label class="dynamic-form-label flex flex-row font-medium mb-1">
    <span v-html="label"></span>
    <span v-if="required" class="text-red-500 ml-1">*</span>
  </label>
</template>

<script setup lang="ts">
const props = defineProps({
  label: {
    type: String,
    required: true
  },
  required: {
    type: Boolean,
    default: false
  }
});
</script>
