import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer className="mt-16 border-t border-[#e7e3d7] bg-rice-green text-white">
      <div className="mx-auto grid max-w-7xl gap-8 px-4 py-12 md:grid-cols-3 lg:px-8">
        <div>
          <h3 className="mb-3 text-xl font-bold">برنج‌سرای ایرانی</h3>
          <p className="text-sm leading-7 text-white/75">خرید برنج معتبر، شفاف و مستقیم از عرضه‌کنندگان ایرانی.</p>
        </div>
        <div>
          <h3 className="mb-3 font-bold">دسترسی سریع</h3>
          <div className="grid gap-2 text-sm text-white/75">
            <Link to="/products">محصولات</Link>
            <Link to="/about">درباره ما</Link>
            <Link to="/contact">تماس با ما</Link>
            <Link to="/legal">قوانین و حریم خصوصی</Link>
          </div>
        </div>
        <div>
          <h3 className="mb-3 font-bold">پشتیبانی</h3>
          <p className="text-sm leading-7 text-white/75">خدمات ثبت سفارش و پیگیری از طریق حساب کاربری در دسترس است.</p>
        </div>
      </div>
      <div className="border-t border-white/10 py-4 text-center text-xs text-white/60">© {new Date().getFullYear()} برنج‌سرای ایرانی</div>
    </footer>
  )
}
