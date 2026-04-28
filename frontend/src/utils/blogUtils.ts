/**
 * Calculate reading time based on content length
 * Average reading speed: 200 words per minute
 */
export function calculateReadingTime(content: string): number {
  if (!content) return 0;
  
  // Remove HTML tags and count words
  const plainText = content.replace(/<[^>]*>/g, '');
  const wordCount = plainText.trim().split(/\s+/).length;
  
  // Calculate reading time (minimum 1 minute)
  const readingTime = Math.max(1, Math.ceil(wordCount / 200));
  
  return readingTime;
}

/**
 * Format reading time for display
 */
export function formatReadingTime(minutes: number): string {
  if (minutes === 1) return '1 min read';
  return `${minutes} min read`;
}

/**
 * Get author display name
 */
export function getAuthorDisplayName(author: { first_name: string; last_name: string }): string {
  return `${author.first_name} ${author.last_name}`.trim();
}

/**
 * Get author avatar URL with fallback
 */
export function getAuthorAvatar(author: { image: string | null; first_name: string; last_name: string }): string {
  if (author.image) return author.image;
  
  // Generate initials-based avatar URL (using a service like UI Avatars)
  const initials = `${author.first_name.charAt(0)}${author.last_name.charAt(0)}`.toUpperCase();
  return `https://ui-avatars.com/api/?name=${initials}&background=3B82F6&color=ffffff&size=40`;
}