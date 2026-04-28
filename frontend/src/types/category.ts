export type Category = {
  id: string;
  name: string;
  slug: string;
  parent: string | null;
  image: string | null;
  description: string | null;
  is_featured: boolean;
  children: Category[];
  created_at: string;
  updated_at: string;
};
