<template>
  <div class="dynamic-form-field">
    <DynamicFormLabel :label="field.label" :required="field.required" />

    <div v-if="field.description" class="dynamic-form-description text-gray-600 text-sm mb-2" v-html="field.description"></div>

    <DynamicFormControl
      :as="field.as"
      v-model="modelValue"
      v-bind="controlProps"
      :field-data="field"
    />

    <DynamicFormMessage :errors="error" />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import DynamicFormControl from '~/components/DynamicFormControl.vue';

const props = defineProps({
  name: {
    type: String,
    required: true
  },
  field: {
    type: Object,
    required: true
  },
  modelValue: {
    type: [String, Number, Array, Object],
    default: ''
  },
  error: {
    type: Array,
    default: () => []
  }
});
const emit = defineEmits(['update:modelValue']);

// Prepare extra properties for the control.
// This removes properties that DynamicFormField already handles.
const controlProps = computed(() => {
  const { defaultValue, label, schema, ...rest } = props.field;
  return rest;
});

const modelValue = computed({
  get() {
    return props.modelValue;
  },
  set(val) {
    emit('update:modelValue', val);
  }
});
</script>
