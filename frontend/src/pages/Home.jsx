import { useURLScanner } from '../hooks/useURLScanner'
import { Header } from '../components/Header'
import { Hero } from '../components/Hero'
import { URLScanner } from '../components/URLScanner'
import { ScanResult } from '../components/ScanResult'
import { Footer } from '../components/Footer'
import { lazy, Suspense } from 'react'

const ChatAssistant = lazy(() => import('../components/ChatAssistant'));

export default function Home() {
  const {
    inputValue,
    setInputValue,
    scanResult,
    isLoading: isScanLoading,
    handleScan,
    error
  } = useURLScanner()

  return (
    <div className="min-h-screen flex flex-col dot-grid glow-indigo bg-white dark:bg-gray-950 transition-colors duration-300">
      <Header />
      <main className="flex-1 flex flex-col items-center justify-center px-4 sm:px-6 pt-20 sm:pt-24">
        <Hero />
        <div className="w-full flex flex-col items-center space-y-4 sm:space-y-6">
          <URLScanner 
            inputValue={inputValue} 
            setInputValue={setInputValue} 
            isLoading={isScanLoading} 
            handleScan={handleScan}
            error={error}
          />
          <ScanResult scanResult={scanResult} />
        </div>
      </main>
      <Footer />
      <Suspense fallback={null}>
        <ChatAssistant />
      </Suspense>
    </div>
  )
}