import { useForm } from 'react-hook-form'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import { getErrorMessage } from '../utils/format'

export default function LoginPage() {
  const { login } = useAuth()
  const { notify } = useToast()
  const navigate = useNavigate()
  const location = useLocation()
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm()

  const submit = async (values) => {
    try {
      await login(values.phone_number, values.password)
      notify('ورود با موفقیت انجام شد.')
      navigate(location.state?.from || '/profile', { replace: true })
    } catch (error) {
      notify(getErrorMessage(error), 'error')
    }
  }

  return (
    <div className="mx-auto max-w-md px-4 py-16">
      <div className="rounded-3xl border border-[#ebe7dc] bg-white p-6 shadow-xl sm:p-8">
        <h1 className="text-2xl font-bold text-rice-green">ورود به حساب کاربری</h1>
        <form onSubmit={handleSubmit(submit)} className="mt-7 space-y-4">
          <div><label className="mb-2 block text-sm">شماره موبایل</label><input dir="ltr" inputMode="tel" {...register('phone_number', { required: 'شماره موبایل الزامی است' })} className="w-full rounded-xl border border-stone-200 px-4 py-3 text-left" placeholder="+989121234567" />{errors.phone_number && <p className="mt-1 text-xs text-red-600">{errors.phone_number.message}</p>}</div>
          <div><label className="mb-2 block text-sm">رمز عبور</label><input dir="ltr" type="password" {...register('password', { required: 'رمز عبور الزامی است' })} className="w-full rounded-xl border border-stone-200 px-4 py-3 text-left" />{errors.password && <p className="mt-1 text-xs text-red-600">{errors.password.message}</p>}</div>
          <button disabled={isSubmitting} className="w-full rounded-xl bg-rice-green py-3 font-bold text-white disabled:opacity-60">{isSubmitting ? 'در حال ورود...' : 'ورود'}</button>
        </form>
        <p className="mt-5 text-center text-sm text-stone-500">حساب ندارید؟ <Link to="/register" className="font-bold text-rice-gold">ثبت‌نام کنید</Link></p>
      </div>
    </div>
  )
}
