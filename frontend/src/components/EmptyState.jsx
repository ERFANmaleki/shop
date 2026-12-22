export default function EmptyState({ title, description, action }) {
  return (
    <div className="rounded-3xl border border-dashed border-stone-300 bg-white px-6 py-16 text-center">
      <h2 className="text-xl font-bold text-rice-green">{title}</h2>
      {description && <p className="mt-2 text-sm text-stone-500">{description}</p>}
      {action}
    </div>
  )
}
