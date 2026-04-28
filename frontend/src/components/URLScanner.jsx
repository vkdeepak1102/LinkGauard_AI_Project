export const URLScanner = ({ inputValue, setInputValue, isLoading, handleScan }) => {
  return (
    <div className="w-full max-w-2xl mx-3 sm:mx-4 relative">
      <div className="w-full bg-white dark:bg-[#1e293b] border border-gray-200 dark:border-gray-700/50 shadow-sm focus-within:shadow-md transition-shadow rounded-xl sm:rounded-2xl flex items-center p-1.5 sm:p-2 relative outline-none">
        <input
          type="url"
          className="flex-1 w-full bg-transparent border-none outline-none focus:outline-none focus:border-transparent focus:ring-0 text-sm sm:text-base md:text-lg placeholder-gray-400 dark:placeholder-gray-500 text-gray-900 dark:text-gray-100 h-12 sm:h-14 px-3 sm:px-4 min-w-0"
          placeholder="Enter URL to analyze..."
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          disabled={isLoading}
          onKeyDown={(e) => e.key === 'Enter' && inputValue && !isLoading && handleScan()}
        />
        <button 
          onClick={() => handleScan()}
          disabled={isLoading || !inputValue}
          className={`shrink-0 h-10 sm:h-11 w-10 sm:w-11 flex items-center justify-center rounded-full transition-all mr-1.5 sm:mr-2 ${isLoading || !inputValue ? 'bg-gray-100 dark:bg-gray-700 text-gray-400 dark:text-gray-500' : 'bg-blue-600 text-white hover:bg-blue-700 shadow-md hover:shadow-lg'}`}
        >
          {isLoading ? (
            <div className="w-4 sm:w-5 h-4 sm:h-5 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
          ) : (
            <svg className="w-4 sm:w-5 h-4 sm:h-5" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
              <line x1="5" y1="12" x2="19" y2="12"></line>
              <polyline points="12 5 19 12 12 19"></polyline>
            </svg>
          )}
        </button>
      </div>
    </div>
  )
}