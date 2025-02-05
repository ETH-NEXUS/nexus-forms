<template>
  <div class="w-full flex justify-end">
    <button
      :disabled="loading"
      class="dynamic-form-submit rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700"
      type="submit"
    >
      <slot>Submit</slot>
    </button>
  </div>
</template>

<script lang="ts" setup>
const props = defineProps({
  loading: {
    type: Boolean,
    default: false,
  },
});
</script>
