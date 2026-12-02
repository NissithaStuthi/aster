import { useEffect, useState } from 'react'
import { apiRequest } from '../api/client'
import { useAuth } from '../context/useAuth'

/**
 * Syncs bookmarked opportunity IDs with /api/v1/saved when authenticated,
 * falling back to local component state for unauthenticated visitors.
 */
export default function useBookmarks(opportunityType) {
  const { token, isAuthenticated } = useAuth()
  const [savedIds, setSavedIds] = useState(() => new Set())

  useEffect(() => {
    let active = true
    if (!isAuthenticated || !token) return

    apiRequest(`/api/v1/saved?opportunity_type=${opportunityType}`, { token })
      .then((rows) => {
        if (active && Array.isArray(rows)) {
          setSavedIds(new Set(rows.map((r) => r.target_id)))
        }
      })
      .catch(() => {})

    return () => {
      active = false
    }
  }, [opportunityType, token, isAuthenticated])

  const toggleSave = async (targetId) => {
    const currentlySaved = savedIds.has(targetId)
    setSavedIds((prev) => {
      const next = new Set(prev)
      if (currentlySaved) next.delete(targetId)
      else next.add(targetId)
      return next
    })

    if (!isAuthenticated || !token) return

    try {
      if (currentlySaved) {
        await apiRequest(`/api/v1/saved/${opportunityType}/${targetId}`, {
          method: 'DELETE',
          token,
        })
      } else {
        await apiRequest('/api/v1/saved', {
          method: 'POST',
          token,
          body: { opportunity_type: opportunityType, target_id: targetId },
        })
      }
    } catch {
      // Revert optimistic toggle if backend request failed
      setSavedIds((prev) => {
        const next = new Set(prev)
        if (currentlySaved) next.add(targetId)
        else next.delete(targetId)
        return next
      })
    }
  }

  return { savedIds, toggleSave }
}
