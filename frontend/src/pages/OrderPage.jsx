import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { api } from '../services/api'
import { useToast } from '../context/ToastContext'
import { formatToman, getErrorMessage } from '../utils/format'
import Loading from '../components/Loading'

export default function OrderPage() {
  const { id } = useParams()
  const { notify } = useToast()
  const [order, setOrder] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get(`/orders/${id}/`).then(({ data }) => setOrder(data)).finally(() => setLoading(false))
  }, [id])

  const cancel = async () => {
    try {
      const { data } = await api.post(`/orders/${id}/cancel/`)
      setOrder(data)
      notify('سفارش لغو شد.')
    } catch (error) {
      notify(getErrorMessage(error), 'error')
    }
  }

  if (loading) return <Loading />
  if (!order) return <div className="mx-auto max-w-5xl px-4 py-16">سفارش پیدا نشد.</div>
  return (
    <div className="mx-auto max-w-5xl px-4 py-10 lg:px-8">
      <div className="flex flex-wrap items-center justify-between gap-4"><div><h1 className="text-2xl font-bold text-rice-green">جزئیات سفارش</h1><p dir="ltr" className="mt-1 text-sm text-stone-500">{order.order_number}</p></div>{order.status === 'PENDING' && <button onClick={cancel} className="rounded-xl border border-red-200 px-4 py-2 text-sm text-red-700">لغو سفارش</button>}</div>
      <div className="mt-6 rounded-2xl border border-[#ebe7dc] bg-white p-5">
        {order.items.map((item) => <div key={item.id} className="flex justify-between border-b py-4 last:border-0"><div><strong>{item.product_name}</strong><p className="mt-1 text-sm text-stone-500">{item.weight_kg} کیلوگرم • تعداد {item.quantity}</p></div><strong>{formatToman(item.line_total)}</strong></div>)}
        <div className="mt-4 grid gap-2 border-t pt-4 text-sm"><div className="flex justify-between"><span>جمع جزء</span><span>{formatToman(order.subtotal)}</span></div><div className="flex justify-between"><span>تخفیف</span><span>{formatToman(order.discount_amount)}</span></div><div className="flex justify-between text-lg font-bold text-rice-green"><span>مبلغ کل</span><span>{formatToman(order.total)}</span></div></div>
      </div>
    </div>
  )
}
