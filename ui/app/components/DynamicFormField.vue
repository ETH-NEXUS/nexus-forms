<template>
  <div class="dynamic-form-field">
    <DynamicFormLabel :label="field.label" :required="field.required" />

    <div v-if="field.description" 
    class="dynamic-form-description text-gray-600 text-sm mb-2" 
    v-html="processedDescription"></div>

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

// Process description to add target="_blank" to all links
const processedDescription = computed(() => {
  // If no description is provided, return empty string
  if (!props.field.description) return '';
  
  // Determine which description to use - prefer the rendered version if available
  const descriptionContent = props.field.description_rendered || props.field.description;
  
  // Simple string replacement to add target and rel attributes to all links
  // This works by finding the opening <a tag and inserting the attributes
  return descriptionContent.replace(
    /<a\s/g, 
    '<a target="_blank" rel="noopener noreferrer" '
  );
});
</script>

<style>
/* Using a more specific selector to target links in descriptions */
a {
  color: #3b82f6; /* blue-500 */
  text-decoration: underline;
  font-weight: 500;
  transition: color 0.2s ease;
}

a:hover {
  color: #2563eb; /* blue-600 */
}

a:visited {
  color: #7c3aed; /* violet-600 */
}
</style>
