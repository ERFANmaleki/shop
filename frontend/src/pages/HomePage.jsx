import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowLeft, Leaf, ShieldCheck, Sprout, Truck } from 'lucide-react'
import { api } from '../services/api'
import ProductCard from '../components/ProductCard'
import Loading from '../components/Loading'
import EmptyState from '../components/EmptyState'

export default function HomePage() {
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([api.get('/products/?ordering=-created_at'), api.get('/categories/')])
      .then(([productResponse, categoryResponse]) => {
        setProducts(productResponse.data.results || productResponse.data)
        setCategories(categoryResponse.data.results || categoryResponse.data)
      })
      .catch(() => {
        setProducts([])
        setCategories([])
      })
      .finally(() => setLoading(false))
  }, [])

  return (
    <>
      <section className="overflow-hidden bg-rice-cream">
        <div className="mx-auto grid max-w-7xl items-center gap-10 px-4 py-14 md:grid-cols-2 lg:px-8 lg:py-20">
          <div>
            <span className="inline-flex rounded-full bg-white px-4 py-2 text-sm text-rice-olive shadow-sm">برنج اصیل ایران، تازه و درجه یک</span>
            <h1 className="mt-5 text-4xl font-extrabold leading-tight text-rice-green md:text-6xl">طعم واقعی برنج ایرانی در سفره شما</h1>
            <p className="mt-5 max-w-xl text-base leading-8 text-stone-600">از بین انواع برنج طارم، هاشمی و صدری، بسته‌بندی مناسب خود را انتخاب کنید.</p>
            <Link to="/products" className="mt-7 inline-flex items-center gap-2 rounded-full bg-rice-green px-7 py-3 font-semibold text-white shadow-lg shadow-rice-green/20">
              مشاهده محصولات <ArrowLeft size={18} />
            </Link>
          </div>
          <div className="relative mx-auto h-72 w-full max-w-lg md:h-96">
            <div className="absolute inset-8 rounded-[45%_55%_60%_40%] bg-rice-olive/15" />
            <div className="absolute inset-16 grid place-items-center rounded-full bg-rice-green text-white shadow-2xl shadow-rice-green/20">
              <Leaf size={100} strokeWidth={1} />
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-14 lg:px-8">
        <div className="grid gap-4 md:grid-cols-3">
          {[
            [ShieldCheck, 'کیفیت تضمین‌شده', 'محصولات معتبر و دارای مشخصات کامل'],
            [Truck, 'ارسال امن', 'بسته‌بندی مناسب برای حفظ تازگی'],
            [Sprout, 'خاستگاه ایرانی', 'نمایش منبع و برند هر محصول'],
          ].map(([Icon, title, text]) => (
            <div key={title} className="flex gap-4 rounded-2xl border border-[#ebe7dc] bg-white p-5">
              <Icon className="shrink-0 text-rice-gold" />
              <div><h3 className="font-bold text-rice-green">{title}</h3><p className="mt-1 text-sm text-stone-500">{text}</p></div>
            </div>
          ))}
        </div>
      </section>

      {categories.length > 0 && (
        <section className="mx-auto max-w-7xl px-4 pb-6 lg:px-8">
          <h2 className="text-2xl font-bold text-rice-green">دسته‌بندی‌ها</h2>
          <div className="mt-5 flex flex-wrap gap-3">
            {categories.map((category) => (
              <Link key={category.id} to={`/products?category=${category.slug}`} className="rounded-full border border-rice-olive/30 bg-white px-5 py-3 text-sm text-rice-green hover:bg-rice-cream">
                {category.name}
              </Link>
            ))}
          </div>
        </section>
      )}

      <section className="mx-auto max-w-7xl px-4 py-12 lg:px-8">
        <div className="mb-6 flex items-center justify-between">
          <div><span className="text-sm text-rice-gold">جدیدترین‌ها</span><h2 className="mt-1 text-2xl font-bold text-rice-green">محصولات تازه اضافه‌شده</h2></div>
          <Link to="/products" className="text-sm font-semibold text-rice-olive">همه محصولات</Link>
        </div>
        {loading ? <Loading /> : products.length ? (
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">{products.slice(0, 8).map((product) => <ProductCard key={product.id} product={product} />)}</div>
        ) : (
          <EmptyState title="هنوز محصولی ثبت نشده است" description="پس از ثبت محصولات در پنل مدیریت، آن‌ها در این صفحه نمایش داده می‌شوند." />
        )}
      </section>

      <section className="bg-rice-green text-white">
        <div className="mx-auto grid max-w-7xl gap-6 px-4 py-14 md:grid-cols-[1fr_auto] md:items-center lg:px-8">
          <div><h2 className="text-2xl font-bold">برنجی که برای سفره ایرانی ساخته شده است</h2><p className="mt-3 text-sm leading-7 text-white/70">اطلاعات محصول، وزن، موجودی و قیمت‌ها مستقیماً از بک‌اند دریافت می‌شوند.</p></div>
          <Link to="/about" className="rounded-full border border-white/30 px-6 py-3 text-center text-sm">شناخت فروشگاه</Link>
        </div>
      </section>
    </>
  )
}
