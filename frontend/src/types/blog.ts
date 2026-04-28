export interface BlogCategory {
    id: string;
    name: string;
    slug: string;
    post_count?: number;
}

export interface BlogAuthor {
    id: string;
    email: string;
    first_name: string;
    last_name: string;
    image: string | null;
}

export interface Blog {
    id: string;
    title: string;
    slug: string;
    content: string;
    image: string | null;
    mainImage: string | null;
    imageUrl: string | null;
    category: BlogCategory;
    author: BlogAuthor;
    tags: string[];
    is_active: boolean;
    is_featured: boolean;
    is_popular: boolean;
    meta_title: string | null;
    meta_description: string | null;
    created_at: string;
    updated_at: string;
}
