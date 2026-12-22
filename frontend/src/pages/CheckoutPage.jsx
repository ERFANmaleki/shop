import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { useNavigate } from 'react-router-dom'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'
import { useToast } from '../context/ToastContext'
import { formatToman, getErrorMessage } from '../utils/format'

export default function CheckoutPage() {
  const { user } = useAuth()
  const { cart, refreshCart } = useCart()
  const { notify } = useToast()
  const navigate = useNavigate()
  const [discount, setDiscount] = useState(null)
  const [discountError, setDiscountError] = useState('')
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm({
    defaultValues: { phone_number: user?.phone_number || '' },
  })

  const validateDiscount = async (event) => {
    event.preventDefault()
    const code = new FormData(event.currentTarget).get('code')?.trim()
    if (!code) return
    setDiscountError('')
    try {
      const { data } = await api.post('/discounts/validate/', { code })
      setDiscount(data)
    } catch (error) {
      setDiscount(null)
      setDiscountError(getErrorMessage(error))
    }
  }

  const submit = async (values) => {
    try {
      const payload = { ...values }
      if (discount?.code) payload.discount_code = discount.code
      const { data: order } = await api.post('/orders/create/', payload)
      const { data: payment } = await api.post('/payments/', { order_id: order.id })
      await api.post(`/payments/${payment.id}/verify/`)
      await refreshCart()
      notify('سفارش ثبت شد.')
      navigate(`/orders/${order.id}`, { state: { paymentComplete: true } })
    } catch (error) {
      notify(getErrorMessage(error), 'error')
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <h1 className="text-3xl font-bold text-rice-green">تکمیل سفارش و پرداخت</h1>
      <div className="mt-7 grid gap-6 lg:grid-cols-[1fr_360px]">
        <form id="checkout-form" onSubmit={handleSubmit(submit)} className="rounded-2xl border border-[#ebe7dc] bg-white p-6">
          <h2 className="mb-5 font-bold text-rice-green">اطلاعات ارسال</h2>
          <div className="grid gap-4">
            <div><label className="mb-2 block text-sm">آدرس ارسال</label><textarea {...register('shipping_address', { required: 'آدرس الزامی است', minLength: { value: 8, message: 'آدرس کامل‌تر وارد کنید' } })} rows="4" className="w-full rounded-xl border px-4 py-3" />{errors.shipping_address && <p className="mt-1 text-xs text-red-600">{errors.shipping_address.message}</p>}</div>
            <div><label className="mb-2 block text-sm">شماره تماس</label><input dir="ltr" {...register('phone_number', { required: 'شماره تماس الزامی است' })} className="w-full rounded-xl border px-4 py-3" />{errors.phone_number && <p className="mt-1 text-xs text-red-600">{errors.phone_number.message}</p>}</div>
          </div>
        </form>
        <aside className="h-fit space-y-4 rounded-2xl bg-rice-cream p-6">
          <h2 className="font-bold text-rice-green">خلاصه پرداخت</h2>
          <form onSubmit={validateDiscount} className="flex gap-2"><input name="code" dir="ltr" className="min-w-0 flex-1 rounded-xl border bg-white px-3 py-2" placeholder="کد تخفیف" /><button className="rounded-xl bg-rice-olive px-4 text-sm text-white">اعمال</button></form>
          {discountError && <p className="text-sm text-red-600">{discountError}</p>}
          {discount && <p className="text-sm text-rice-green">تخفیف {formatToman(discount.discount_amount)} اعمال شد.</p>}
          <div className="flex justify-between border-t border-rice-olive/20 pt-4"><span>مبلغ قابل پرداخت</span><strong>{formatToman(discount?.total || cart?.total)}</strong></div>
          <button form="checkout-form" type="submit" disabled={isSubmitting || !cart?.items?.length} className="w-full rounded-xl bg-rice-gold py-3 font-bold text-white disabled:opacity-50">{isSubmitting ? 'در حال ثبت...' : 'ثبت و اجرای پرداخت نمونه'}</button>
        </aside>
      </div>
    </div>
  )
}
