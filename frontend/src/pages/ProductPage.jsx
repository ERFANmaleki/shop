import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Minus, Plus, ShoppingBag } from 'lucide-react'
import { api } from '../services/api'
import { useCart } from '../context/CartContext'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import { formatToman, getErrorMessage } from '../utils/format'
import Loading from '../components/Loading'
import EmptyState from '../components/EmptyState'
import { getProductImage } from '../utils/productImage'

export default function ProductPage() {
  const { slug } = useParams()
  const navigate = useNavigate()
  const { addItem } = useCart()
  const { user } = useAuth()
  const { notify } = useToast()
  const [product, setProduct] = useState(null)
  const [variantId, setVariantId] = useState('')
  const [quantity, setQuantity] = useState(1)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    api.get(`/products/${slug}/`)
      .then(({ data }) => {
        setProduct(data)
        const first = data.variants?.find((variant) => variant.is_active && variant.stock_quantity > 0)
        setVariantId(first?.id || '')
      })
      .catch(() => setProduct(null))
      .finally(() => setLoading(false))
  }, [slug])

  const selectedVariant = product?.variants?.find((variant) => variant.id === Number(variantId))

  const submit = async () => {
    if (!selectedVariant) return
    if (!user) {
      await addItem(selectedVariant.id, quantity)
      navigate('/login', { state: { from: '/cart', pendingCart: true } })
      return
    }
    try {
      await addItem(selectedVariant.id, quantity)
      notify('محصول به سبد اضافه شد.')
    } catch (error) {
      notify(getErrorMessage(error), 'error')
    }
  }

  if (loading) return <Loading />
  if (!product) return <div className="mx-auto max-w-7xl px-4 py-16"><EmptyState title="محصول یافت نشد" description="این محصول موجود نیست یا حذف شده است." /></div>

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <div className="grid gap-8 md:grid-cols-2">
        <div className="aspect-square overflow-hidden rounded-3xl bg-rice-cream">
          <img src={getProductImage(product)} alt={product.name} className="h-full w-full object-cover" />
        </div>
        <div>
          <span className="text-sm text-rice-gold">{product.category_name} • {product.origin} • {product.brand}</span>
          <h1 className="mt-2 text-3xl font-bold text-rice-green">{product.name}</h1>
          <p className="mt-5 leading-8 text-stone-600">{product.description || 'توضیحات این محصول هنوز در بک‌اند ثبت نشده است.'}</p>

          <div className="mt-7">
            <label className="mb-3 block font-bold text-rice-green">انتخاب وزن بسته‌بندی</label>
            <div className="flex flex-wrap gap-2">
              {product.variants?.map((variant) => (
                <button key={variant.id} type="button" disabled={!variant.is_active || variant.stock_quantity < 1} onClick={() => setVariantId(String(variant.id))} className={`rounded-xl border px-4 py-3 text-sm ${Number(variantId) === variant.id ? 'border-rice-green bg-rice-green text-white' : 'border-stone-200 bg-white'} disabled:opacity-40`}>
                  {variant.weight_kg} کیلوگرم
                </button>
              ))}
            </div>
          </div>

          {selectedVariant && (
            <>
              <div className="mt-6 rounded-2xl bg-rice-cream p-5">
                <div className="flex items-center justify-between"><span className="text-stone-500">قیمت</span><strong className="text-2xl text-rice-green">{formatToman(selectedVariant.price)}</strong></div>
                <div className="mt-2 text-sm text-stone-500">موجودی: {selectedVariant.stock_quantity} بسته</div>
              </div>
              <div className="mt-5 flex items-center gap-3">
                <div className="flex items-center rounded-xl border border-stone-200">
                  <button type="button" onClick={() => setQuantity((value) => Math.max(1, value - 1))} className="p-3"><Minus size={16} /></button>
                  <span className="min-w-10 text-center">{quantity}</span>
                  <button type="button" onClick={() => setQuantity((value) => Math.min(selectedVariant.stock_quantity, value + 1))} className="p-3"><Plus size={16} /></button>
                </div>
                <button type="button" onClick={submit} className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-rice-gold px-5 py-3 font-bold text-white"><ShoppingBag size={19} />افزودن به سبد</button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
