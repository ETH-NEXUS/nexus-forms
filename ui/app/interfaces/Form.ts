interface Option {
  label: string;
  value: string;
}

interface Metadata {
  options?: Option[];
}

export interface Question {
  id: number;
  label: string;
  label_rendered: string;
  description: string;
  description_rendered: string;
  required: boolean;
  type: string;
  metadata: Metadata;
}

export interface Form {
  id: number;
  questions: Question[];
  title: string;
  slug: string;
  introduction: string;
  introduction_rendered: string;
}
