<template>
  <div class="dynamic-form-field">
    <DynamicFormLabel :label="field.label" :required="field.required" />

    <div v-if="field.description" 
    class="dynamic-form-description  mb-2 inline-block text-sm text-gray-300"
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
/* Styling for markdown elements in descriptions */

/* Links */
.dynamic-form-description a {
  color: #3b82f6; /* blue-500 */
  text-decoration: underline;
  font-weight: 500;
  transition: color 0.2s ease;
}

.dynamic-form-description a:hover {
  color: #2563eb; /* blue-600 */
}

.dynamic-form-description a:visited {
  color: #7c3aed; /* violet-600 */
}

/* Lists */
.dynamic-form-description ul {
  list-style-type: disc;
  padding-left: 1.5rem;
  margin: 0.75rem 0;
}

.dynamic-form-description ol {
  list-style-type: decimal;
  padding-left: 1.5rem;
  margin: 0.75rem 0;
}

.dynamic-form-description li > ul,
.dynamic-form-description li > ol {
  margin-top: 0.25rem;
  margin-bottom: 0.5rem;
}

/* Headings */
.dynamic-form-description h1,
.dynamic-form-description h2,
.dynamic-form-description h3,
.dynamic-form-description h4,
.dynamic-form-description h5,
.dynamic-form-description h6 {
  font-weight: 600;
  line-height: 1.25;
  margin-top: 1.5rem;
  margin-bottom: 0.75rem;
}

.dynamic-form-description h1 {
  font-size: 1.5rem;
}

.dynamic-form-description h2 {
  font-size: 1.25rem;
}

.dynamic-form-description h3 {
  font-size: 1.125rem;
}

/* Paragraphs and spacing */
.dynamic-form-description p {
  margin-bottom: 0.75rem;
}

/* Blockquotes */
.dynamic-form-description blockquote {
  border-left: 4px solid #e5e7eb; /* gray-200 */
  padding-left: 1rem;
  margin-left: 0;
  margin-right: 0;
  font-style: italic;
  color: #4b5563; /* gray-600 */
}

/* Code blocks and inline code */
.dynamic-form-description pre {
  background-color: #f3f4f6; /* gray-100 */
  border-radius: 0.375rem;
  padding: 1rem;
  overflow-x: auto;
  margin: 0.75rem 0;
}

.dynamic-form-description code {
  background-color: #f3f4f6; /* gray-100 */
  border-radius: 0.25rem;
  padding: 0.125rem 0.25rem;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.875em;
}

/* Tables */
.dynamic-form-description table {
  border-collapse: collapse;
  width: 100%;
  margin: 0.75rem 0;
}

.dynamic-form-description th,
.dynamic-form-description td {
  border: 1px solid #e5e7eb; /* gray-200 */
  padding: 0.5rem;
  text-align: left;
}

.dynamic-form-description th {
  background-color: #f9fafb; /* gray-50 */
  font-weight: 600;
}

/* Horizontal rule */
.dynamic-form-description hr {
  border: 0;
  border-top: 1px solid #e5e7eb; /* gray-200 */
  margin: 1.5rem 0;
}
</style>
