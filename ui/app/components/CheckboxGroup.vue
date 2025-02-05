<template>
  <div>
    <div
      v-for="option in options"
      :key="option[optionValue]"
      class="flex items-center space-x-2 mb-1"
    >
      <Checkbox
        :value="option[optionValue]"
        :checked="modelValue.includes(option[optionValue])"
        @change="handleChange(option, $event.target.checked)"
      />
      <span>{{ option[optionLabel] }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { defineProps, defineEmits } from 'vue'
import Checkbox from 'primevue/checkbox'

const props = defineProps({
  modelValue: {
    type: Array,
    default: () => []
  },
  options: {
    type: Array,
    required: true
  },
  optionLabel: {
    type: String,
    default: 'label'
  },
  optionValue: {
    type: String,
    default: 'value'
  }
})

const emit = defineEmits(['update:modelValue'])

const handleChange = (option: any, checked: boolean) => {
  let newValue = [...props.modelValue]
  const value = option[props.optionValue]
  if (checked) {
    if (!newValue.includes(value)) {
      newValue.push(value)
    }
  } else {
    newValue = newValue.filter((v) => v !== value)
  }
  emit('update:modelValue', newValue)
}
</script>
