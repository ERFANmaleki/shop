const RICE_IMAGES = [
  'https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=900&q=85',
  'https://images.unsplash.com/photo-1536304993881-ff6e9eefa2a6?auto=format&fit=crop&w=900&q=85',
  'https://images.unsplash.com/photo-1586487012321-a1b5d2c8d6e3?auto=format&fit=crop&w=900&q=85',
]

export function getProductImage(product) {
  if (!product) return RICE_IMAGES[0]
  if (
    typeof product.main_image === 'string'
    && /^https?:\/\//.test(product.main_image)
    && product.main_image.includes('images.unsplash.com')
  ) {
    return product.main_image
  }
  if (typeof product.category_name === 'string' && product.category_name.includes('طبیعی')) {
    return RICE_IMAGES[1]
  }
  if (typeof product.rice_type === 'string' && product.rice_type === 'SADRI') {
    return RICE_IMAGES[2]
  }
  return RICE_IMAGES[(product.id || 0) % RICE_IMAGES.length]
}
