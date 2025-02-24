<template>
  <form @submit.prevent="onSubmit">
    <div v-for="[key, field] in sortedFields" :key="key" class="mb-9">
      {{ field.position }}
      <DynamicFormField :name="key" :field="field" v-model="formValues[key]" :error="errors[key]" />
    </div>

    <slot name="submit">
      <DynamicFormSubmit :loading="loading" />
    </slot>
  </form>
</template>

<script setup lang="ts">
import { reactive, ref, computed } from 'vue';

const props = defineProps({
  fields: {
    type: Object,
    required: true,
  },
});
const emit = defineEmits(['submit']);

const formValues = reactive<Record<string, any>>({});
const errors = reactive<Record<string, any>>({});
const loading = ref(false);

const sortedFields = computed(() => {
  return Object.entries(props.fields).sort((a, b) => a[1].position - b[1].position);
});

for (const key in props.fields) {
  formValues[key] = props.fields[key].defaultValue;
}

const onSubmit = () => {
  let valid = true;
  for (const key in props.fields) {
    const field = props.fields[key];
    if (field.schema) {
      try {
        field.schema.parse(formValues[key]);
        errors[key] = [];
      } catch (e: any) {
        valid = false;
        errors[key] = e.errors;
      }
    }
  }
  emit('submit', { valid, values: { ...formValues } });
};
</script>
