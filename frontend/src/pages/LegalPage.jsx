export default function LegalPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-14 lg:px-8">
      <h1 className="text-4xl font-bold text-rice-green">قوانین و حریم خصوصی</h1>
      <div className="mt-6 space-y-5 leading-8 text-stone-600">
        <p>قیمت‌ها، موجودی، تخفیف‌ها و مجموع نهایی سفارش‌ها توسط بک‌اند محاسبه و بررسی می‌شوند.</p>
        <p>رمز عبور در LocalStorage ذخیره نمی‌شود. توکن تازه‌سازی برای ماندن ورود در sessionStorage مرورگر نگهداری می‌شود و توکن دسترسی فقط در حافظه نگهداری می‌گردد.</p>
        <p>پرداخت فعلی از طریق پرداخت Mock بک‌اند انجام می‌شود و نباید برای تراکنش مالی واقعی استفاده شود.</p>
      </div>
    </div>
  )
}
