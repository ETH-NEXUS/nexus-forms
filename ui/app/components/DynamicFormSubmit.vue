<template>
  <div class="w-full flex justify-end">
    <button
      :disabled="loading"
      class="dynamic-form-submit inline-block mb-4 py-5 text-sm text-blue-800 uppercase font-bold btn bg-yellow-500 hover:bg-yellow-400 transition duration-200"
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

<style scoped>

.btn {
  width: 50%;
  margin: 0 auto;
}

</style>
