import { useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { Menu, Search, ShoppingBag, UserRound, X } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'

export default function Header() {
  const [open, setOpen] = useState(false)
  const [search, setSearch] = useState('')
  const navigate = useNavigate()
  const { user } = useAuth()
  const { cart } = useCart()
  const count = cart?.items?.reduce((sum, item) => sum + item.quantity, 0) || 0

  const submitSearch = (event) => {
    event.preventDefault()
    navigate(`/products${search.trim() ? `?search=${encodeURIComponent(search.trim())}` : ''}`)
  }

  const linkClass = ({ isActive }) =>
    `transition hover:text-rice-gold ${isActive ? 'text-rice-gold' : ''}`

  return (
    <header className="sticky top-0 z-50 border-b border-[#e7e3d7] bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center gap-3 px-4 py-3 lg:px-8">
        <button className="rounded-lg p-2 lg:hidden" onClick={() => setOpen(!open)} aria-label="منو">
          {open ? <X size={22} /> : <Menu size={22} />}
        </button>
        <Link to="/" className="flex items-center gap-2">
          <span className="grid h-10 w-10 place-items-center rounded-full bg-rice-green text-xl text-white">بر</span>
          <div>
            <strong className="block text-lg text-rice-green">برنج سرای ایرانی</strong>
            <small className="hidden text-[11px] text-stone-500 sm:block">انتخاب اصیل غذاهای ایرانی</small>
          </div>
        </Link>
        <form onSubmit={submitSearch} className="mr-auto hidden max-w-md flex-1 md:flex">
          <div className="flex w-full overflow-hidden rounded-full border border-stone-200 bg-stone-50">
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              className="w-full bg-transparent px-4 py-2 outline-none"
              placeholder="جستجوی برنج..."
            />
            <button className="bg-rice-green px-4 text-white" aria-label="جستجو"><Search size={18} /></button>
          </div>
        </form>
        <Link to={user ? '/profile' : '/login'} className="rounded-full p-2 text-rice-green hover:bg-rice-cream">
          <UserRound size={21} />
        </Link>
        <Link to="/cart" className="relative rounded-full p-2 text-rice-green hover:bg-rice-cream">
          <ShoppingBag size={22} />
          {count > 0 && <span className="absolute -left-1 -top-1 grid h-5 min-w-5 place-items-center rounded-full bg-rice-gold px-1 text-[10px] text-white">{count}</span>}
        </Link>
      </div>
      <nav className={`${open ? 'grid' : 'hidden'} border-t border-stone-100 px-4 py-3 lg:flex lg:justify-center lg:gap-8 lg:px-8`}>
        <NavLink to="/" end className={linkClass}>خانه</NavLink>
        <NavLink to="/products" className={linkClass}>محصولات</NavLink>
        <NavLink to="/about" className={linkClass}>درباره ما</NavLink>
        <NavLink to="/contact" className={linkClass}>تماس با ما</NavLink>
      </nav>
      {open && (
        <form onSubmit={submitSearch} className="px-4 pb-3 md:hidden">
          <input value={search} onChange={(event) => setSearch(event.target.value)} className="w-full rounded-full border border-stone-200 px-4 py-2" placeholder="جستجوی برنج..." />
        </form>
      )}
    </header>
  )
}
