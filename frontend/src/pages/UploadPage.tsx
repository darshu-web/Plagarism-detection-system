import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, Link2, Loader2 } from 'lucide-react'
import { apiClient } from '../api/client'

export default function UploadPage() {
    const navigate = useNavigate()
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)
    const [url, setUrl] = useState('')
    const [uploadMode, setUploadMode] = useState<'file' | 'url'>('file')

    const onDrop = async (acceptedFiles: File[]) => {
        if (acceptedFiles.length === 0) return

        const file = acceptedFiles[0]
        setLoading(true)
        setError(null)

        try {
            const response = await apiClient.uploadFile(file)

            // Start analysis automatically
            await apiClient.startAnalysis(response.job_id)

            // Navigate to analysis page
            navigate(`/analyze/${response.job_id}`)
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Failed to upload file')
            setLoading(false)
        }
    }

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'application/pdf': ['.pdf'],
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
            'text/plain': ['.txt'],
            'text/markdown': ['.md']
        },
        maxFiles: 1,
        disabled: loading
    })

    const handleUrlSubmit = async (e: React.FormEvent) => {
        e.preventDefault()
        if (!url.trim()) return

        setLoading(true)
        setError(null)

        try {
            const response = await apiClient.uploadUrl(url)
            await apiClient.startAnalysis(response.job_id)
            navigate(`/analyze/${response.job_id}`)
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Failed to submit URL')
            setLoading(false)
        }
    }

    return (
        <div className="min-h-screen flex flex-col">
            {/* Header */}
            <header className="bg-white shadow-sm">
                <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
                    <div className="flex items-center space-x-3">
                        <FileText className="h-8 w-8 text-brand-blue" />
                        <h1 className="text-3xl font-bold text-gray-900">AntiPlagiarism</h1>
                    </div>
                    <p className="mt-2 text-sm text-gray-600">
                        Production-grade plagiarism detection with web and academic database search
                    </p>
                </div>
            </header>

            {/* Main Content */}
            <main className="flex-1 max-w-5xl mx-auto px-4 py-12 sm:px-6 lg:px-8 w-full">
                <div className="bg-white rounded-2xl shadow-xl p-8">
                    <h2 className="text-2xl font-semibold text-gray-900 mb-6">
                        Upload Document for Analysis
                    </h2>

                    {/* Mode Toggle */}
                    <div className="flex space-x-4 mb-8">
                        <button
                            onClick={() => setUploadMode('file')}
                            className={`flex items-center space-x-2 px-6 py-3 rounded-lg font-medium transition-all ${uploadMode === 'file'
                                    ? 'bg-brand-blue text-white shadow-md'
                                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                                }`}
                        >
                            <Upload className="h-5 w-5" />
                            <span>Upload File</span>
                        </button>
                        <button
                            onClick={() => setUploadMode('url')}
                            className={`flex items-center space-x-2 px-6 py-3 rounded-lg font-medium transition-all ${uploadMode === 'url'
                                    ? 'bg-brand-blue text-white shadow-md'
                                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                                }`}
                        >
                            <Link2 className="h-5 w-5" />
                            <span>Submit URL</span>
                        </button>
                    </div>

                    {error && (
                        <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
                            <p className="text-red-800 text-sm">{error}</p>
                        </div>
                    )}

                    {/* File Upload */}
                    {uploadMode === 'file' && (
                        <div
                            {...getRootProps()}
                            className={`border-3 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all ${isDragActive
                                    ? 'border-brand-blue bg-blue-50'
                                    : 'border-gray-300 hover:border-brand-blue hover:bg-gray-50'
                                } ${loading ? 'opacity-50 cursor-not-allowed' : ''}`}
                        >
                            <input {...getInputProps()} />

                            {loading ? (
                                <div className="flex flex-col items-center space-y-4">
                                    <Loader2 className="h-16 w-16 text-brand-blue animate-spin" />
                                    <p className="text-xl font-medium text-gray-700">Uploading...</p>
                                </div>
                            ) : (
                                <>
                                    <Upload className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                                    {isDragActive ? (
                                        <p className="text-xl font-medium text-brand-blue">Drop your file here</p>
                                    ) : (
                                        <>
                                            <p className="text-xl font-medium text-gray-700 mb-2">
                                                Drag & drop your document here
                                            </p>
                                            <p className="text-gray-500 mb-4">or click to browse</p>
                                            <p className="text-sm text-gray-400">
                                                Supported formats: PDF, DOCX, TXT, MD (max 50MB)
                                            </p>
                                        </>
                                    )}
                                </>
                            )}
                        </div>
                    )}

                    {/* URL Input */}
                    {uploadMode === 'url' && (
                        <form onSubmit={handleUrlSubmit} className="space-y-4">
                            <div>
                                <label htmlFor="url" className="block text-sm font-medium text-gray-700 mb-2">
                                    Document URL
                                </label>
                                <input
                                    type="url"
                                    id="url"
                                    value={url}
                                    onChange={(e) => setUrl(e.target.value)}
                                    placeholder="https://example.com/document.pdf"
                                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-brand-blue focus:border-transparent"
                                    disabled={loading}
                                    required
                                />
                            </div>

                            <button
                                type="submit"
                                disabled={loading || !url.trim()}
                                className="w-full bg-brand-blue text-white py-4 rounded-lg font-semibold hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                            >
                                {loading ? (
                                    <>
                                        <Loader2 className="h-5 w-5 animate-spin" />
                                        <span>Submitting...</span>
                                    </>
                                ) : (
                                    <>
                                        <Link2 className="h-5 w-5" />
                                        <span>Analyze URL</span>
                                    </>
                                )}
                            </button>
                        </form>
                    )}

                    {/* Info Section */}
                    <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-6">
                        <div className="text-center p-4">
                            <div className="bg-blue-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-3">
                                <FileText className="h-8 w-8 text-brand-blue" />
                            </div>
                            <h3 className="font-semibold text-gray-900 mb-1">Document Processing</h3>
                            <p className="text-sm text-gray-600">Advanced OCR and text extraction</p>
                        </div>

                        <div className="text-center p-4">
                            <div className="bg-purple-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-3">
                                <svg className="h-8 w-8 text-purple-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                                </svg>
                            </div>
                            <h3 className="font-semibold text-gray-900 mb-1">Multi-Source Search</h3>
                            <p className="text-sm text-gray-600">Web + Academic databases</p>
                        </div>

                        <div className="text-center p-4">
                            <div className="bg-green-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-3">
                                <svg className="h-8 w-8 text-green-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                                </svg>
                            </div>
                            <h3 className="font-semibold text-gray-900 mb-1">Detailed Reports</h3>
                            <p className="text-sm text-gray-600">Comprehensive PDF & ZIP exports</p>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    )
}
