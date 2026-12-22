import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../services/api'
import { formatToman } from '../utils/format'
import Loading from '../components/Loading'
import EmptyState from '../components/EmptyState'

const labels = { PENDING: 'در انتظار پرداخت', PAID: 'پرداخت‌شده', PROCESSING: 'در حال پردازش', SHIPPED: 'ارسال‌شده', DELIVERED: 'تحویل‌شده', CANCELLED: 'لغو‌شده' }

export default function OrdersPage() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/orders/').then(({ data }) => setOrders(data.results || data)).finally(() => setLoading(false))
  }, [])

  if (loading) return <Loading />
  return (
    <div className="mx-auto max-w-5xl px-4 py-10 lg:px-8">
      <h1 className="text-3xl font-bold text-rice-green">سفارش‌های من</h1>
      {orders.length ? <div className="mt-6 space-y-3">{orders.map((order) => (
        <Link key={order.id} to={`/orders/${order.id}`} className="flex items-center justify-between rounded-2xl border border-[#ebe7dc] bg-white p-5">
          <div><p className="font-bold text-rice-green">سفارش {order.order_number.slice(0, 8)}</p><p className="mt-1 text-sm text-stone-500">{labels[order.status] || order.status}</p></div><strong>{formatToman(order.total)}</strong>
        </Link>
      ))}</div> : <div className="mt-7"><EmptyState title="سفارشی ندارید" /></div>}
    </div>
  )
}
