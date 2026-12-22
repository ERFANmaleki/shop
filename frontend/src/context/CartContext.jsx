import { createContext, useContext, useEffect, useState } from 'react'
import { api } from '../services/api'
import { useAuth } from './AuthContext'

const CartContext = createContext(null)
const PENDING_CART_KEY = 'pending-cart'

export function CartProvider({ children }) {
  const { user } = useAuth()
  const [cart, setCart] = useState(null)
  const [loading, setLoading] = useState(false)

  const refreshCart = async () => {
    if (!user) {
      setCart(null)
      return
    }
    setLoading(true)
    try {
      const { data } = await api.get('/cart/')
      setCart(data)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    refreshCart()
  }, [user])

  const syncPendingItems = async () => {
    const pending = JSON.parse(sessionStorage.getItem(PENDING_CART_KEY) || '[]')
    if (!pending.length) return
    for (const item of pending) {
      await api.post('/cart/items/', item)
    }
    sessionStorage.removeItem(PENDING_CART_KEY)
  }

  useEffect(() => {
    if (user) syncPendingItems().then(refreshCart).catch(() => refreshCart())
  }, [user])

  const addItem = async (variantId, quantity = 1) => {
    if (!user) {
      const pending = JSON.parse(sessionStorage.getItem(PENDING_CART_KEY) || '[]')
      const existing = pending.find((item) => item.variant_id === variantId)
      if (existing) existing.quantity += quantity
      else pending.push({ variant_id: variantId, quantity })
      sessionStorage.setItem(PENDING_CART_KEY, JSON.stringify(pending))
      return
    }
    await api.post('/cart/items/', { variant_id: variantId, quantity })
    await refreshCart()
  }

  const updateItem = async (itemId, quantity) => {
    await api.patch(`/cart/items/${itemId}/`, { quantity })
    await refreshCart()
  }

  const removeItem = async (itemId) => {
    await api.delete(`/cart/items/${itemId}/`)
    await refreshCart()
  }

  return (
    <CartContext.Provider value={{ cart, loading, refreshCart, addItem, updateItem, removeItem }}>
      {children}
    </CartContext.Provider>
  )
}

export function useCart() {
  return useContext(CartContext)
}
