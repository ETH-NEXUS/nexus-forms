<template>
  <component
    :is="asComponent"
    v-model="modelValue"
    v-bind="restProps"
    :field-data="fieldData"
  />
</template>

<script setup lang="ts">
import { computed, useAttrs } from 'vue'
import InputText from 'primevue/inputtext'
import Select from 'primevue/select'
import DynamicFileUpload from '@/components/DynamicFileUpload.vue'
import CheckboxGroup from '~/components/CheckboxGroup.vue'

const props = defineProps({
  as: {
    type: String,
    default: 'InputText'
  },
  modelValue: {
    type: [String, Number, Array, Object],
    default: ''
  },
  fieldData: {
    type: Object,
    required: false
  }
})
const emit = defineEmits(['update:modelValue'])

const componentMapping: Record<string, any> = {
  InputText,
  Select,       // For single-select fields
  DynamicFileUpload,
  CheckboxGroup // For multiple-select fields
}

const asComponent = computed(() => {
  return componentMapping[props.as] || props.as
})

const restProps = computed(() => useAttrs())

const modelValue = computed({
  get() {
    return props.modelValue
  },
  set(val) {
    emit('update:modelValue', val)
  }
})
</script>
