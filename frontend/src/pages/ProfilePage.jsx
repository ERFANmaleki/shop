import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { Link } from 'react-router-dom'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import { getErrorMessage } from '../utils/format'

export default function ProfilePage() {
  const { user, setUser, logout } = useAuth()
  const { notify } = useToast()
  const { register, handleSubmit, reset } = useForm()
  const [passwordLoading, setPasswordLoading] = useState(false)

  useEffect(() => {
    if (user) reset({ first_name: user.first_name, last_name: user.last_name, email: user.email || '' })
  }, [user, reset])

  const updateProfile = async (values) => {
    try {
      const { data } = await api.patch('/auth/profile/', values)
      setUser(data)
      notify('پروفایل به‌روزرسانی شد.')
    } catch (error) {
      notify(getErrorMessage(error), 'error')
    }
  }

  const changePassword = async (event) => {
    event.preventDefault()
    setPasswordLoading(true)
    const form = new FormData(event.currentTarget)
    try {
      await api.post('/auth/change-password/', {
        current_password: form.get('current_password'),
        new_password: form.get('new_password'),
      })
      event.currentTarget.reset()
      notify('رمز عبور تغییر کرد.')
    } catch (error) {
      notify(getErrorMessage(error), 'error')
    } finally {
      setPasswordLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 lg:px-8">
      <h1 className="text-3xl font-bold text-rice-green">حساب کاربری</h1>
      <div className="mt-6 grid gap-5 md:grid-cols-[250px_1fr]">
        <aside className="rounded-2xl border border-[#ebe7dc] bg-white p-4">
          <p className="font-bold">{user?.first_name} {user?.last_name}</p><p dir="ltr" className="mt-1 text-sm text-stone-500">{user?.phone_number}</p>
          <div className="mt-5 grid gap-2"><Link to="/orders" className="rounded-xl px-3 py-2 hover:bg-rice-cream">سفارش‌های من</Link><button onClick={logout} className="rounded-xl px-3 py-2 text-right text-red-700 hover:bg-red-50">خروج از حساب</button></div>
        </aside>
        <div className="grid gap-5">
          <form onSubmit={handleSubmit(updateProfile)} className="rounded-2xl border border-[#ebe7dc] bg-white p-6">
            <h2 className="mb-5 font-bold text-rice-green">اطلاعات شخصی</h2>
            <div className="grid gap-4 sm:grid-cols-2">
              <input {...register('first_name')} className="rounded-xl border px-4 py-3" placeholder="نام" />
              <input {...register('last_name')} className="rounded-xl border px-4 py-3" placeholder="نام خانوادگی" />
              <input {...register('email')} type="email" dir="ltr" className="rounded-xl border px-4 py-3 sm:col-span-2" placeholder="ایمیل" />
            </div>
            <button className="mt-5 rounded-xl bg-rice-green px-5 py-3 text-sm font-bold text-white">ذخیره تغییرات</button>
          </form>
          <form onSubmit={changePassword} className="rounded-2xl border border-[#ebe7dc] bg-white p-6">
            <h2 className="mb-5 font-bold text-rice-green">تغییر رمز عبور</h2>
            <div className="grid gap-4 sm:grid-cols-2">
              <input name="current_password" type="password" required dir="ltr" className="rounded-xl border px-4 py-3" placeholder="رمز فعلی" />
              <input name="new_password" type="password" required dir="ltr" className="rounded-xl border px-4 py-3" placeholder="رمز جدید" />
            </div>
            <button disabled={passwordLoading} className="mt-5 rounded-xl border border-rice-green px-5 py-3 text-sm font-bold text-rice-green disabled:opacity-50">تغییر رمز</button>
          </form>
        </div>
      </div>
    </div>
  )
}
