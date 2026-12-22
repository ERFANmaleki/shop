import { Link } from 'react-router-dom'
import { Package, Wheat } from 'lucide-react'
import { formatToman } from '../utils/format'
import { getProductImage } from '../utils/productImage'

export default function ProductCard({ product }) {
  const image = getProductImage(product)
  return (
    <article className="group overflow-hidden rounded-3xl border border-[#ebe7dc] bg-white shadow-[0_12px_35px_rgba(31,77,54,0.06)] transition hover:-translate-y-1 hover:shadow-[0_18px_45px_rgba(31,77,54,0.12)]">
      <Link to={`/products/${product.slug}`} className="block">
        <div className="relative aspect-[4/3] overflow-hidden bg-rice-cream">
          {image ? (
            <img src={image} alt={product.name} className="h-full w-full object-cover transition duration-500 group-hover:scale-105" />
          ) : (
            <div className="grid h-full place-items-center text-rice-olive"><Wheat size={68} strokeWidth={1} /></div>
          )}
        </div>
        <div className="p-5">
          <div className="mb-2 flex items-center gap-2 text-xs text-stone-500">
            <Package size={14} />
            <span>{product.category_name || 'دسته‌بندی'}</span>
          </div>
          <h3 className="font-bold text-rice-green">{product.name}</h3>
          <p className="mt-2 line-clamp-2 min-h-10 text-sm leading-6 text-stone-500">{product.description || 'برنج مرغوب ایرانی با کیفیت تضمین‌شده.'}</p>
          <div className="mt-4 flex items-center justify-between">
            <span className="text-xs text-stone-400">شروع قیمت از</span>
            <strong className="text-lg text-rice-green">{formatToman(product.price)}</strong>
          </div>
        </div>
      </Link>
    </article>
  )
}
