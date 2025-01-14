<script setup lang="ts">
import { ref, onMounted } from 'vue';
const formStore = useFormStore();
const route = useRoute();
const router = useRouter();
const toast = useToast();

const slug = route.params.slug;
const loading = ref(false);
const answers = ref({});


onMounted(async () => {
  try {
    await formStore.fetchForm(slug)
  } catch (error) {
    toast.add({ severity: 'error', summary: 'Error', detail: error.message });
    await router.push('/');
  }
});

const form = formStore.form;

const submitForm = async () => {
  try {
    loading.value = true;
    await formStore.submitAnswers(slug, answers.value);
    toast.add({ severity: 'success', summary: 'Success', detail: 'Form submitted successfully!' });
    await router.push('/');
  } catch (error) {
    toast.add({ severity: 'error', summary: 'Error', detail: error.message });
  } finally {
    loading.value = false;
  }
};
</script>


<template>
  <div class="form-page">
    <h1>{{ form.title }}</h1>
    <p v-html="form.introduction_rendered"></p>

    <div v-for="(question, index) in form.questions" :key="question.id" class="question">
      <QuestionRenderer
        :question="question"
        v-model="answers[question.id]"
      />
    </div>

    <Button
      label="Submit"
      class="mt-4"
      :loading="loading"
      @click="submitForm"
    />
  </div>
</template>

<style scoped>
.form-page {
  max-width: 800px;
  margin: auto;
  padding: 20px;
}
</style>
