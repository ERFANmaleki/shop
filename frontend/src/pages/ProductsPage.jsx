import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { api } from '../services/api'
import ProductCard from '../components/ProductCard'
import Loading from '../components/Loading'
import EmptyState from '../components/EmptyState'

export default function ProductsPage() {
  const [params, setParams] = useSearchParams()
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [pagination, setPagination] = useState({ count: 0, next: null, previous: null })

  useEffect(() => {
    api.get('/categories/').then(({ data }) => setCategories(data.results || data)).catch(() => setCategories([]))
  }, [])

  useEffect(() => {
    setLoading(true)
    setError('')
    api.get('/products/', { params: Object.fromEntries(params.entries()) })
      .then(({ data }) => {
        setProducts(data.results || data)
        setPagination({ count: data.count || data.length, next: data.next, previous: data.previous })
      })
      .catch(() => setError('فهرست محصولات در این لحظه قابل دریافت نیست. اتصال سرور را بررسی کنید.'))
      .finally(() => setLoading(false))
  }, [params])

  const setFilter = (key, value) => {
    const next = new URLSearchParams(params)
    if (value) next.set(key, value)
    else next.delete(key)
    next.delete('page')
    setParams(next)
  }

  const changePage = (url) => {
    if (!url) return
    const page = new URL(url, window.location.origin).searchParams.get('page')
    setFilter('page', page)
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <div className="mb-8"><span className="text-sm text-rice-gold">فروشگاه برنج</span><h1 className="mt-1 text-3xl font-bold text-rice-green">همه محصولات</h1></div>
      <div className="mb-7 grid gap-3 rounded-2xl border border-[#ebe7dc] bg-white p-4 sm:grid-cols-2 lg:grid-cols-5">
        <input value={params.get('search') || ''} onChange={(event) => setFilter('search', event.target.value)} className="rounded-xl border border-stone-200 px-4 py-3 outline-none focus:border-rice-olive" placeholder="نام یا توضیحات..." />
        <select value={params.get('category') || ''} onChange={(event) => setFilter('category', event.target.value)} className="rounded-xl border border-stone-200 px-4 py-3 outline-none">
          <option value="">همه دسته‌ها</option>
          {categories.map((category) => <option key={category.id} value={category.slug}>{category.name}</option>)}
        </select>
        <select value={params.get('weight_kg') || ''} onChange={(event) => setFilter('weight_kg', event.target.value)} className="rounded-xl border border-stone-200 px-4 py-3 outline-none">
          <option value="">همه وزن‌ها</option><option value="5">۵ کیلوگرم</option><option value="10">۱۰ کیلوگرم</option><option value="20">۲۰ کیلوگرم</option>
        </select>
        <input type="number" value={params.get('min_price') || ''} onChange={(event) => setFilter('min_price', event.target.value)} className="rounded-xl border border-stone-200 px-4 py-3 outline-none" placeholder="کمترین قیمت" />
        <select value={params.get('ordering') || '-created_at'} onChange={(event) => setFilter('ordering', event.target.value)} className="rounded-xl border border-stone-200 px-4 py-3 outline-none">
          <option value="-created_at">جدیدترین</option><option value="price">کمترین قیمت</option><option value="-price">بیشترین قیمت</option>
        </select>
      </div>
      {loading ? <Loading /> : error ? <EmptyState title="خطا در دریافت محصولات" description={error} /> : products.length ? (
        <>
          <p className="mb-4 text-sm text-stone-500">{pagination.count} محصول پیدا شد</p>
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">{products.map((product) => <ProductCard key={product.id} product={product} />)}</div>
          {(pagination.next || pagination.previous) && (
            <div className="mt-8 flex justify-center gap-3">
              <button disabled={!pagination.previous} onClick={() => changePage(pagination.previous)} className="rounded-xl border px-5 py-2 disabled:opacity-40">قبلی</button>
              <button disabled={!pagination.next} onClick={() => changePage(pagination.next)} className="rounded-xl border px-5 py-2 disabled:opacity-40">بعدی</button>
            </div>
          )}
        </>
      ) : <EmptyState title="محصولی پیدا نشد" description="فیلترها را تغییر دهید یا بعداً دوباره مراجعه کنید." />}
    </div>
  )
}
