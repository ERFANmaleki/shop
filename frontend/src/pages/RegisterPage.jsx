import { useForm } from 'react-hook-form'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import { getErrorMessage } from '../utils/format'

export default function RegisterPage() {
  const { register: registerUser } = useAuth()
  const { notify } = useToast()
  const navigate = useNavigate()
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm()

  const submit = async (values) => {
    try {
      await registerUser(values)
      notify('ثبت‌نام انجام شد. اکنون وارد شوید.')
      navigate('/login')
    } catch (error) {
      notify(getErrorMessage(error), 'error')
    }
  }

  return (
    <div className="mx-auto max-w-md px-4 py-16">
      <div className="rounded-3xl border border-[#ebe7dc] bg-white p-6 shadow-xl sm:p-8">
        <h1 className="text-2xl font-bold text-rice-green">ایجاد حساب کاربری</h1>
        <form onSubmit={handleSubmit(submit)} className="mt-7 space-y-4">
          {[
            ['first_name', 'نام'],
            ['last_name', 'نام خانوادگی'],
            ['phone_number', 'شماره موبایل'],
            ['email', 'ایمیل (اختیاری)'],
          ].map(([name, label]) => (
            <div key={name}><label className="mb-2 block text-sm">{label}</label><input dir={name === 'phone_number' || name === 'email' ? 'ltr' : 'rtl'} type={name === 'email' ? 'email' : 'text'} {...register(name, { required: name === 'email' ? false : `${label} الزامی است` })} className="w-full rounded-xl border border-stone-200 px-4 py-3" />{errors[name] && <p className="mt-1 text-xs text-red-600">{errors[name].message}</p>}</div>
          ))}
          <div><label className="mb-2 block text-sm">رمز عبور</label><input dir="ltr" type="password" {...register('password', { required: 'رمز عبور الزامی است' })} className="w-full rounded-xl border border-stone-200 px-4 py-3" />{errors.password && <p className="mt-1 text-xs text-red-600">{errors.password.message}</p>}</div>
          <button disabled={isSubmitting} className="w-full rounded-xl bg-rice-green py-3 font-bold text-white disabled:opacity-60">{isSubmitting ? 'در حال ثبت‌نام...' : 'ثبت‌نام'}</button>
        </form>
        <p className="mt-5 text-center text-sm text-stone-500">قبلاً حساب دارید؟ <Link to="/login" className="font-bold text-rice-gold">وارد شوید</Link></p>
      </div>
    </div>
  )
}
