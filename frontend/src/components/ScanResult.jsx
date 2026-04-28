import { ExternalLink } from 'lucide-react'

export const ScanResult = ({ scanResult }) => {
  if (!scanResult) return null

  const handleVisitSite = () => {
    if (scanResult.url && !scanResult.is_suspicious) {
      window.open(scanResult.url, '_blank', 'noopener,noreferrer')
    }
  }

  return (
    <div className={`p-4 sm:p-6 rounded-xl sm:rounded-2xl max-w-2xl w-full mx-3 sm:mx-4 flex items-start gap-3 sm:gap-4 transition-all animate-in fade-in slide-in-from-bottom-4 duration-500 ${scanResult.is_suspicious ? 'bg-red-50 dark:bg-red-950/40 border border-red-100 dark:border-red-900 shadow-sm' : 'bg-green-50 dark:bg-green-950/40 border border-green-100 dark:border-green-900 shadow-sm'}`}>
      <div className={`w-10 h-10 sm:w-12 sm:h-12 rounded-lg sm:rounded-xl flex items-center justify-center shrink-0 ${scanResult.is_suspicious ? 'bg-red-100 dark:bg-red-900/50 text-red-600 dark:text-red-400' : 'bg-green-100 dark:bg-green-900/50 text-green-600 dark:text-green-400'}`}>
        {scanResult.is_suspicious ? (
          <svg className="w-5 h-5 sm:w-6 sm:h-6" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path>
            <line x1="12" y1="9" x2="12" y2="13"></line>
            <line x1="12" y1="17" x2="12.01" y2="17"></line>
          </svg>
        ) : (
          <svg className="w-5 h-5 sm:w-6 sm:h-6" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
            <polyline points="22 4 12 14.01 9 11.01"></polyline>
          </svg>
        )}
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-2 sm:gap-4">
          <div>
            <h3 className={`font-bold text-base sm:text-lg ${scanResult.is_suspicious ? 'text-red-900 dark:text-red-200' : 'text-green-900 dark:text-green-200'}`}>
              {scanResult.is_suspicious ? 'Malicious Activity Detected' : 'URL Appears Safe'}
            </h3>
            <p className={`text-xs sm:text-sm mb-2 sm:mb-3 ${scanResult.is_suspicious ? 'text-red-700 dark:text-red-400' : 'text-green-700 dark:text-green-400'}`}>
              Confidence: {(scanResult.confidence * 100).toFixed(1)}% | Verdict: {scanResult.verdict}
            </p>
          </div>
          
          {!scanResult.is_suspicious && (
            <button
              onClick={handleVisitSite}
              className="flex items-center justify-center gap-1.5 sm:gap-2 px-3 sm:px-4 py-2 bg-green-600 hover:bg-green-700 text-white text-xs sm:text-sm font-bold rounded-lg sm:rounded-xl transition-all shadow-md active:scale-95 whitespace-nowrap"
            >
              Visit Site
              <ExternalLink size={12} className="sm:w-3.5 sm:h-3.5 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" />
            </button>
          )}
        </div>

        <div className="flex flex-wrap gap-1.5 sm:gap-2 mt-2">
          {Object.entries(scanResult.predictions).map(([model, score]) => (
            <span key={model} className={`text-[10px] sm:text-xs font-bold uppercase tracking-wider px-1.5 sm:px-2 py-0.5 sm:py-1 rounded ${score > 0.5 ? 'bg-red-200 dark:bg-red-900 text-red-800 dark:text-red-300' : 'bg-green-200 dark:bg-green-900 text-green-800 dark:text-green-300'}`}>
              {model}: {(score * 100).toFixed(0)}%
            </span>
          ))}
        </div>
      </div>
    </div>
  )
}