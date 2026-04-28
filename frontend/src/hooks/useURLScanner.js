import { useState, useCallback } from 'react'
import { scanUrlAPI } from '../services/api'
import { toast } from 'react-hot-toast'

export const useURLScanner = () => {
  const [inputValue, setInputValue] = useState('')
  const [scanResult, setScanResult] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleScan = useCallback(async (url) => {
    const targetUrl = url || inputValue
    if (!targetUrl) return

    if (!targetUrl.startsWith('http://') && !targetUrl.startsWith('https://')) {
      const msg = 'Protocol required. Please ensure your URL starts with http:// or https://'
      setError(msg)
      toast.error(msg)
      return
    }

    setIsLoading(true)
    setScanResult(null)
    setError(null)

    try {
      const data = await scanUrlAPI(targetUrl)
      setScanResult(data)
      setInputValue('')
    } catch (err) {
      console.error('Scan error:', err)
      const msg = err.response?.data?.detail || err.message || 'Failed to analyze URL'
      setError(msg)
      toast.error(msg)
    } finally {
      setIsLoading(false)
    }
  }, [inputValue])

  return { inputValue, setInputValue, scanResult, isLoading, handleScan, error }
}