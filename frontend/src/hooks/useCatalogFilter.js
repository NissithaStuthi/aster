import { useMemo, useState } from 'react'

/**
 * Shared state hook for catalog search, category filtering, bookmarks, and detail modal.
 */
export default function useCatalogFilter(items, getCategoryValue, getSearchableText) {
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('All')
  const [savedIds, setSavedIds] = useState(() => new Set())
  const [activeItem, setActiveItem] = useState(null)

  const categories = useMemo(() => {
    const unique = new Set(items.map(getCategoryValue))
    return ['All', ...unique]
  }, [items, getCategoryValue])

  const filteredItems = useMemo(() => {
    const query = searchQuery.trim().toLowerCase()
    return items.filter((item) => {
      const matchesCategory =
        selectedCategory === 'All' || getCategoryValue(item) === selectedCategory
      const matchesQuery =
        !query || getSearchableText(item).toLowerCase().includes(query)
      return matchesCategory && matchesQuery
    })
  }, [items, searchQuery, selectedCategory, getCategoryValue, getSearchableText])

  const toggleSave = (id) => {
    setSavedIds((prev) => {
      const next = new Set(prev)
      if (next.has(id)) {
        next.delete(id)
      } else {
        next.add(id)
      }
      return next
    })
  }

  return {
    searchQuery,
    setSearchQuery,
    selectedCategory,
    setSelectedCategory,
    categories,
    filteredItems,
    savedIds,
    toggleSave,
    activeItem,
    setActiveItem,
  }
}
