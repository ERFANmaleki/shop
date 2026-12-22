import { createContext, useContext, useState } from 'react'

const ToastContext = createContext(null)

export function ToastProvider({ children }) {
  const [toast, setToast] = useState(null)

  const notify = (message, type = 'success') => {
    setToast({ message, type })
    window.clearTimeout(window.__toastTimer)
    window.__toastTimer = window.setTimeout(() => setToast(null), 3500)
  }

  return (
    <ToastContext.Provider value={{ notify }}>
      {children}
      {toast && (
        <div className={`fixed bottom-5 left-5 z-[100] rounded-xl px-5 py-3 text-sm text-white shadow-xl ${toast.type === 'error' ? 'bg-red-700' : 'bg-rice-green'}`}>
          {toast.message}
        </div>
      )}
    </ToastContext.Provider>
  )
}

export function useToast() {
  return useContext(ToastContext)
}
