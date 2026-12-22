export function formatToman(value) {
  const number = Number(value || 0)
  return new Intl.NumberFormat('fa-IR').format(number) + ' ریال'
}

export function getErrorMessage(error) {
  const data = error?.response?.data
  if (!data) return 'ارتباط با سرور برقرار نشد.'
  if (typeof data.detail === 'string') return data.detail
  if (typeof data === 'string') return data
  const first = Object.values(data)[0]
  if (Array.isArray(first)) return first[0]
  if (typeof first === 'string') return first
  return 'اطلاعات وارد شده نامعتبر است.'
}
