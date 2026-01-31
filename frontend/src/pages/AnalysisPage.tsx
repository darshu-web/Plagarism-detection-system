import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Loader2, FileText, CheckCircle2, AlertCircle } from 'lucide-react'
import { apiClient, type ReportData } from '../api/client'

export default function AnalysisPage() {
    const { jobId } = useParams<{ jobId: string }>()
    const navigate = useNavigate()
    const [report, setReport] = useState<ReportData | null>(null)
    const [error, setError] = useState<string | null>(null)

    useEffect(() => {
        if (!jobId) return

        const pollInterval = setInterval(async () => {
            try {
                const data = await apiClient.getReport(jobId)
                setReport(data)

                if (data.analysis_complete && data.status === 'completed') {
                    clearInterval(pollInterval)
                    // Navigate to results after a short delay
                    setTimeout(() => {
                        navigate(`/results/${jobId}`)
                    }, 1500)
                } else if (data.status === 'failed') {
                    clearInterval(pollInterval)
                    setError(data.error_message || 'Analysis failed')
                }
            } catch (err: any) {
                console.error('Polling error:', err)
                setError(err.response?.data?.detail || 'Failed to fetch status')
            }
        }, 2000)  // Poll every 2 seconds

        return () => clearInterval(pollInterval)
    }, [jobId, navigate])

    const getStepStatus = (stepName: string): 'pending' | 'active' | 'complete' => {
        if (!report) return 'pending'

        const statusMap: Record<string, number> = {
            'Upload': 0,
            'Extraction': 10,
            'Retrieval': 30,
            'Scoring': 60,
            'Report': 85
        }

        const currentProgress = report.progress_percent || 0
        const stepProgress = statusMap[stepName] || 0

        if (currentProgress > stepProgress + 10) return 'complete'
        if (currentProgress >= stepProgress) return 'active'
        return 'pending'
    }

    const steps = [
        { name: 'Upload', description: 'Document uploaded' },
        { name: 'Extraction', description: 'Extracting text and metadata' },
        { name: 'Retrieval', description: 'Searching web and academic sources' },
        { name: 'Scoring', description: 'Computing similarity scores' },
        { name: 'Report', description: 'Generating report' }
    ]

    return (
        <div className="min-h-screen flex flex-col">
            {/* Header */}
            <header className="bg-white shadow-sm">
                <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
                    <div className="flex items-center space-x-3">
                        <FileText className="h-8 w-8 text-brand-blue" />
                        <h1 className="text-3xl font-bold text-gray-900">AntiPlagiarism</h1>
                    </div>
                </div>
            </header>

            <main className="flex-1 max-w-4xl mx-auto px-4 py-12 sm:px-6 lg:px-8 w-full">
                <div className="bg-white rounded-2xl shadow-xl p-8">
                    {error ? (
                        <div className="text-center">
                            <AlertCircle className="h-16 w-16 text-red-500 mx-auto mb-4" />
                            <h2 className="text-2xl font-semibold text-gray-900 mb-2">Analysis Failed</h2>
                            <p className="text-gray-600 mb-6">{error}</p>
                            <button
                                onClick={() => navigate('/')}
                                className="bg-brand-blue text-white px-6 py-3 rounded-lg font-semibold hover:bg-blue-600 transition-colors"
                            >
                                Upload New Document
                            </button>
                        </div>
                    ) : report?.analysis_complete ? (
                        <div className="text-center">
                            <CheckCircle2 className="h-16 w-16 text-green-500 mx-auto mb-4 animate-pulse" />
                            <h2 className="text-2xl font-semibold text-gray-900 mb-2">Analysis Complete!</h2>
                            <p className="text-gray-600">Redirecting to results...</p>
                        </div>
                    ) : (
                        <>
                            <h2 className="text-2xl font-semibold text-gray-900 mb-2">Analyzing Document</h2>
                            <p className="text-gray-600 mb-8">
                                {report?.document_info?.filename || 'Processing your document...'}
                            </p>

                            {/* Progress Bar */}
                            <div className="mb-12">
                                <div className="flex justify-between text-sm text-gray-600 mb-2">
                                    <span>Progress</span>
                                    <span>{Math.round(report?.progress_percent || 0)}%</span>
                                </div>
                                <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
                                    <div
                                        className="bg-gradient-to-r from-brand-blue to-purple-600 h-full rounded-full transition-all duration-500"
                                        style={{ width: `${report?.progress_percent || 0}%` }}
                                    />
                                </div>
                                {report?.current_step && (
                                    <p className="text-sm text-gray-500 mt-2 italic">{report.current_step}</p>
                                )}
                            </div>

                            {/* Steps */}
                            <div className="space-y-4">
                                {steps.map((step) => {
                                    const status = getStepStatus(step.name)

                                    return (
                                        <div key={step.name} className="flex items-start space-x-4">
                                            <div className="flex-shrink-0 mt-1">
                                                {status === 'complete' ? (
                                                    <CheckCircle2 className="h-6 w-6 text-green-500" />
                                                ) : status === 'active' ? (
                                                    <Loader2 className="h-6 w-6 text-brand-blue animate-spin" />
                                                ) : (
                                                    <div className="h-6 w-6 rounded-full border-2 border-gray-300" />
                                                )}
                                            </div>
                                            <div className="flex-1">
                                                <h3 className={`font-medium ${status === 'active' ? 'text-brand-blue' :
                                                    status === 'complete' ? 'text-gray-900' :
                                                        'text-gray-400'
                                                    }`}>
                                                    {step.name}
                                                </h3>
                                                <p className="text-sm text-gray-500">{step.description}</p>
                                            </div>
                                        </div>
                                    )
                                })}
                            </div>

                            {/* Estimated Time */}
                            <div className="mt-8 p-4 bg-blue-50 rounded-lg">
                                <p className="text-sm text-blue-800 text-center">
                                    Estimated time: 1-3 minutes (depending on document size and search results)
                                </p>
                            </div>
                        </>
                    )}
                </div>
            </main>
        </div>
    )
}
