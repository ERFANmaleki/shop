export default function Loading({ text = 'در حال بارگذاری...' }) {
  return (
    <div className="grid min-h-48 place-items-center py-12">
      <div className="h-9 w-9 animate-spin rounded-full border-4 border-rice-cream border-t-rice-green" />
      <span className="sr-only">{text}</span>
    </div>
  )
}
