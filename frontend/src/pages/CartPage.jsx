import { Link } from 'react-router-dom'
import { Minus, Plus, Trash2 } from 'lucide-react'
import { useCart } from '../context/CartContext'
import { useToast } from '../context/ToastContext'
import { formatToman, getErrorMessage } from '../utils/format'
import Loading from '../components/Loading'
import EmptyState from '../components/EmptyState'

export default function CartPage() {
  const { cart, loading, updateItem, removeItem } = useCart()
  const { notify } = useToast()

  const change = async (item, quantity) => {
    try { await updateItem(item.id, quantity) } catch (error) { notify(getErrorMessage(error), 'error') }
  }

  if (loading) return <Loading />
  const items = cart?.items || []

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <h1 className="text-3xl font-bold text-rice-green">سبد خرید</h1>
      {items.length === 0 ? (
        <div className="mt-7"><EmptyState title="سبد خرید شما خالی است" description="محصول مورد علاقه‌تان را انتخاب کنید." action={<Link to="/products" className="mt-5 inline-block rounded-xl bg-rice-green px-5 py-3 text-sm text-white">مشاهده محصولات</Link>} /></div>
      ) : (
        <div className="mt-7 grid gap-6 lg:grid-cols-[1fr_340px]">
          <div className="space-y-3">
            {items.map((item) => (
              <article key={item.id} className="flex items-center gap-4 rounded-2xl border border-[#ebe7dc] bg-white p-4">
                <div className="grid h-20 w-20 shrink-0 place-items-center rounded-xl bg-rice-cream text-rice-olive">🌾</div>
                <div className="min-w-0 flex-1"><h2 className="truncate font-bold text-rice-green">{item.product_name}</h2><p className="mt-1 text-sm text-stone-500">{item.weight_kg} کیلوگرم • {item.sku}</p><strong className="mt-2 block text-sm">{formatToman(item.line_total)}</strong></div>
                <div className="flex items-center rounded-xl border">
                  <button onClick={() => change(item, Math.max(1, item.quantity - 1))} className="p-2"><Minus size={15} /></button><span className="min-w-8 text-center text-sm">{item.quantity}</span><button onClick={() => change(item, item.quantity + 1)} className="p-2"><Plus size={15} /></button>
                </div>
                <button onClick={() => removeItem(item.id).catch((error) => notify(getErrorMessage(error), 'error'))} className="p-2 text-red-600" aria-label="حذف"><Trash2 size={18} /></button>
              </article>
            ))}
          </div>
          <aside className="h-fit rounded-2xl bg-rice-green p-6 text-white">
            <h2 className="font-bold">خلاصه سفارش</h2>
            <div className="mt-5 flex justify-between border-t border-white/15 pt-5"><span>جمع کل</span><strong>{formatToman(cart.total)}</strong></div>
            <Link to="/checkout" className="mt-5 block rounded-xl bg-rice-gold py-3 text-center font-bold">ادامه برای ثبت سفارش</Link>
          </aside>
        </div>
      )}
    </div>
  )
}
