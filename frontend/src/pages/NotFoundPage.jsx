import { Link } from 'react-router-dom'

export default function NotFoundPage() {
  return (
    <div className="mx-auto max-w-xl px-4 py-24 text-center">
      <p className="text-7xl font-extrabold text-rice-gold">404</p>
      <h1 className="mt-4 text-2xl font-bold text-rice-green">صفحه مورد نظر یافت نشد</h1>
      <Link to="/" className="mt-6 inline-block rounded-xl bg-rice-green px-6 py-3 text-white">بازگشت به خانه</Link>
    </div>
  )
}
