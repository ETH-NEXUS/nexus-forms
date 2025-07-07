<template>
  <label class="dynamic-form-label flex flex-row  mb-1 text-xl font-bold font-heading text-blue-800">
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
