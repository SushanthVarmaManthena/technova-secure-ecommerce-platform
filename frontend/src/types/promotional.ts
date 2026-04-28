export interface PromoBanner {
  id: string;
  title: string;
  subtitle?: string;
  description?: string;
  imageUrl: string;
  link: string;
  buttonText: string;
  backgroundColor?: string;
  textColor?: string;
  discount?: string;
  isActive: boolean;
  type: 'large' | 'small';
  rightAlign?: boolean;
  buttonColor?: string;
}

export interface PromotionalContent {
  largeBanner?: PromoBanner;
  smallBanners: PromoBanner[];
}