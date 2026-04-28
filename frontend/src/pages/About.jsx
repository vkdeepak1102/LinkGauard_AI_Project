import { Header } from '../components/Header'
import { Footer } from '../components/Footer'
import { Shield, BrainCircuit, ExternalLink } from 'lucide-react'
import { lazy, Suspense } from 'react'

const ChatAssistant = lazy(() => import('../components/ChatAssistant'));

export default function About() {
  return (
    <div className="min-h-screen flex flex-col dot-grid glow-indigo bg-white dark:bg-gray-950 transition-colors duration-300">
      <Header />
      <main className="flex-1 max-w-5xl mx-auto px-4 sm:px-6 pt-24 pb-16 w-full animate-in fade-in slide-in-from-bottom-4 duration-700">
        <div className="text-center mb-12">
          <h1 className="text-3xl md:text-5xl font-bold tracking-tight text-gray-900 dark:text-white mb-4">
            Securing Your Web Experience
          </h1>
          <p className="text-gray-600 dark:text-gray-400 max-w-2xl mx-auto text-lg leading-relaxed">
            LinkGuard AI leverages cutting-edge Machine Learning and Large Language Models to proactively detect, explain, and neutralize modern cyber threats.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 md:gap-8">
          {/* Card 1 */}
          <div className="bg-white/60 dark:bg-gray-900/60 backdrop-blur-md border border-gray-100 dark:border-gray-800 p-6 sm:p-8 rounded-2xl shadow-[0_4px_20px_-4px_rgba(0,0,0,0.05)] dark:shadow-[0_4px_20px_-4px_rgba(0,0,0,0.3)] hover:shadow-lg transition-all group">
            <div className="w-14 h-14 bg-indigo-100 dark:bg-indigo-900/40 text-indigo-600 dark:text-indigo-400 rounded-xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-300">
              <BrainCircuit size={28} />
            </div>
            <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-3">AI Security Assistant</h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm leading-relaxed">
              Equipped with a 24/7 Google Gemini-powered chatbot! Whether you need complex threat explanations or daily cybersecurity tips, our assistant is always ready in the bottom-right corner.
            </p>
          </div>

          {/* Card 2 */}
          <div className="bg-white/60 dark:bg-gray-900/60 backdrop-blur-md border border-gray-100 dark:border-gray-800 p-6 sm:p-8 rounded-2xl shadow-[0_4px_20px_-4px_rgba(0,0,0,0.05)] dark:shadow-[0_4px_20px_-4px_rgba(0,0,0,0.3)] hover:shadow-lg transition-all group">
            <div className="w-14 h-14 bg-amber-100 dark:bg-amber-900/40 text-amber-600 dark:text-amber-400 rounded-xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-300">
              <Shield size={28} />
            </div>
            <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-3">44-Feature ML Engine</h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm leading-relaxed">
              Every link is torn down into 44 behavioral data points, from Shannon Entropy to deep subdomain checks. It instantly assesses probabilities for Benign, Social Engineering, and Malware classifications.
            </p>
          </div>

          {/* Card 3 */}
          <div className="bg-white/60 dark:bg-gray-900/60 backdrop-blur-md border border-gray-100 dark:border-gray-800 p-6 sm:p-8 rounded-2xl shadow-[0_4px_20px_-4px_rgba(0,0,0,0.05)] dark:shadow-[0_4px_20px_-4px_rgba(0,0,0,0.3)] hover:shadow-lg transition-all group">
            <div className="w-14 h-14 bg-green-100 dark:bg-green-900/40 text-green-600 dark:text-green-400 rounded-xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-300">
              <ExternalLink size={28} />
            </div>
            <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-3">Direct Safe-Site Launch</h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm leading-relaxed">
              Once the ML Engine verifies a page is 100% safe, bypassing any Typosquatting traps, LinkGuard automatically provides a "Visit Site" button to securely redirect your browser without a second thought.
            </p>
          </div>
        </div>
      </main>
      <Footer />
      <Suspense fallback={null}>
        <ChatAssistant />
      </Suspense>
    </div>
  )
}
