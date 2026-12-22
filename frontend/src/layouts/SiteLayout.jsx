import { Outlet } from 'react-router-dom'
import Header from '../components/Header'
import Footer from '../components/Footer'

export default function SiteLayout() {
  return (
    <div className="min-h-screen bg-[#fdfcf8]">
      <Header />
      <main className="min-h-[65vh]">
        <Outlet />
      </main>
      <Footer />
    </div>
  )
}
