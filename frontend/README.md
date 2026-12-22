# فرانت‌اند فروشگاه برنج

این پروژه React/Vite مستقل است و فقط با endpointهای واقعی Django REST Framework پروژه بک‌اند ارتباط دارد.

## نصب و اجرا

ابتدا بک‌اند را روی پورت 8000 اجرا کنید:

```powershell
cd C:\Users\CentraL\Desktop\python\shop
python manage.py runserver 127.0.0.1:8000
```

سپس فرانت‌اند را در یک ترمینال جدا اجرا کنید:

```powershell
cd C:\Users\CentraL\Desktop\python\shop\frontend
npm install
npm run dev
```

آدرس توسعه: `http://127.0.0.1:5173`

در Vite، همه درخواست‌های `/api` به `http://127.0.0.1:8000` پروکسی می‌شوند؛ بنابراین برای توسعه نیاز به تغییر بک‌اند یا افزودن CORS نیست.

## APIهای استفاده‌شده

- احراز هویت: `POST /api/auth/register/`, `POST /api/auth/login/`, `POST /api/auth/token/refresh/`, `POST /api/auth/logout/`
- حساب: `GET/PATCH /api/auth/profile/`, `POST /api/auth/change-password/`
- دسته‌ها و محصولات: `GET/POST /api/categories/`, `GET /api/products/`, `GET /api/products/{slug}/`
- سبد: `GET /api/cart/`, `POST /api/cart/items/`, `PATCH/DELETE /api/cart/items/{item_id}/`
- تخفیف: `POST /api/discounts/validate/`
- سفارش: `POST /api/orders/create/`, `GET /api/orders/`, `GET /api/orders/{id}/`, `POST /api/orders/{id}/cancel/`
- پرداخت: `POST /api/payments/`, `POST /api/payments/{payment_id}/verify/`

## داده‌های نمایشی

دیتابیس محلی شامل ۵ حساب نمایشی، ۳ دسته، ۱۲ محصول برنج و ۳۶ بسته‌بندی ۵، ۱۰ و ۲۰ کیلوگرمی است.

حساب آزمایش سبد خرید:

- شماره موبایل: `09121000001`
- رمز عبور: `RiceDemo123!`

این حساب یک سبد شامل دو بسته دارد. حساب مدیر نمونه شمارهٔ `09129999999` و همان رمز عبور دارد. تمام قیمت‌های نمایشی برحسب ریال ثبت شده‌اند و حدودهای بازار روز برای برنج‌های رایج ایران در نظر گرفته شده‌اند.

## امنیت توکن

توکن دسترسی فقط در حافظه Axios نگهداری می‌شود. Refresh Token در `sessionStorage` نگهداری می‌شود، نه LocalStorage. برای امنیت production مناسب‌تر است که Refresh Token در کوکی HttpOnly نگهداری شود، اما این تغییر نیازمند بک‌اند و عمداً خارج از محدوده فرانت‌اند است.

سبد احراز هویت‌شده مستقیماً از بک‌اند خوانده می‌شود و در پاسخ API، قیمت و مجموع فقط از سوی سرور محاسبه می‌شوند.

## قابلیت‌های غیرقابل پیاده‌سازی

- پرداخت واقعی Zarinpal یا درگاه کارت وجود ندارد؛ فقط جریان Mock موجود استفاده شده است.
- API مرتبط‌های محصول یا endpoint پیشنهاد ویژه پرفروش ندارد؛ صفحه اصلی جدیدترین محصولات واقعی را نمایش می‌دهد.
- شماره تماس، شبکه‌های اجتماعی و متن‌های قانونی اختصاصی در بک‌اند وجود ندارد؛ لذا صفحات مربوطه اطلاعات فرضی منتشر نمی‌کنند.

## دستورات بررسی

```powershell
npm run lint
npm run build
npm run dev
```
