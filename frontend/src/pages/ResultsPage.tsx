import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { FileText, Download, ArrowLeft, Loader2 } from 'lucide-react'
import { apiClient, type ReportData, type Match } from '../api/client'

export default function ResultsPage() {
    const { jobId } = useParams<{ jobId: string }>()
    const navigate = useNavigate()
    const [report, setReport] = useState<ReportData | null>(null)
    const [loading, setLoading] = useState(true)
    const [, setSelectedMatch] = useState<Match | null>(null)
    const [downloadingFormat, setDownloadingFormat] = useState<string | null>(null)

    useEffect(() => {
        loadReport()
    }, [jobId])

    const loadReport = async () => {
        if (!jobId) return

        try {
            const data = await apiClient.getReport(jobId)

            if (!data.analysis_complete) {
                // Redirect back to analysis if not complete
                navigate(`/analyze/${jobId}`)
                return
            }

            setReport(data)
        } catch (err) {
            console.error('Failed to load report:', err)
        } finally {
            setLoading(false)
        }
    }

    const handleDownload = async (format: 'pdf' | 'zip' | 'json') => {
        if (!jobId) return

        setDownloadingFormat(format)
        try {
            const blob = await apiClient.downloadReport(jobId, format)

            // Create download link
            const url = window.URL.createObjectURL(blob)
            const a = document.createElement('a')
            a.href = url
            a.download = `plagiarism_report_${jobId}.${format}`
            document.body.appendChild(a)
            a.click()
            window.URL.revokeObjectURL(url)
            document.body.removeChild(a)
        } catch (err) {
            console.error(`Failed to download ${format}:`, err)
            alert(`Failed to download ${format.toUpperCase()} report`)
        } finally {
            setDownloadingFormat(null)
        }
    }

    const getSimilarityColor = (percent: number): string => {
        if (percent < 15) return 'text-green-600'
        if (percent < 40) return 'text-yellow-600'
        return 'text-red-600'
    }

    const getSimilarityBgColor = (percent: number): string => {
        if (percent < 15) return 'bg-green-100'
        if (percent < 40) return 'bg-yellow-100'
        return 'bg-red-100'
    }

    // Helper to render text with highlights
    const renderHighlightedParagraph = (paragraph: { text: string; char_start: number }) => {
        const { text, char_start } = paragraph;
        const char_end = char_start + text.length;

        // Find matches that overlap with this paragraph
        // FILTER: Only show matches with similarity > 50% OR if they are explicitly typed as plagiarized
        // This prevents the whole document from being red if the similarity is just low-level noise
        const relevantMatches = report!.matches.filter(m =>
            (m.span_start < char_end) && (m.span_end > char_start) &&
            ((m.span_score > 0.5) || (m.match_type === 'exact'))
        ).sort((a, b) => a.span_start - b.span_start);

        if (relevantMatches.length === 0) {
            return <span>{text}</span>;
        }

        // Build chunks
        const chunks = [];
        let currentIdx = 0; // Relative to paragraph text start

        relevantMatches.forEach(match => {
            // Calculate relative intersection
            const relativeStart = Math.max(0, match.span_start - char_start);
            const relativeEnd = Math.min(text.length, match.span_end - char_start);

            // Handle overlaps: if new match starts before currentIdx, clip it
            const functionalStart = Math.max(relativeStart, currentIdx);

            if (functionalStart >= relativeEnd) {
                // Completely contained in previous processed match, skip
                return;
            }

            if (functionalStart > currentIdx) {
                // Non-highlighted text before match
                chunks.push(
                    <span key={`text-${char_start}-${currentIdx}`}>
                        {text.slice(currentIdx, functionalStart)}
                    </span>
                );
            }

            // Highlighted text
            chunks.push(
                <span
                    key={`match-${match.id}`}
                    className="bg-red-200 text-red-900 cursor-pointer border-b-2 border-red-400 font-medium hover:bg-red-300 transition-colors"
                    title={`Match: ${match.source_title || 'Source'} (${(match.span_score * 100).toFixed(0)}%)`}
                    onClick={(e) => {
                        e.stopPropagation();
                        setSelectedMatch(match);
                    }}
                >
                    {text.slice(functionalStart, relativeEnd)}
                </span>
            );

            currentIdx = Math.max(currentIdx, relativeEnd);
        });

        // Remaining text
        if (currentIdx < text.length) {
            chunks.push(
                <span key={`text-end-${char_start}`}>
                    {text.slice(currentIdx)}
                </span>
            );
        }

        return <>{chunks}</>;
    };

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center">
                <Loader2 className="h-12 w-12 text-brand-blue animate-spin" />
            </div>
        )
    }

    if (!report) {
        return (
            <div className="min-h-screen flex items-center justify-center">
                <div className="text-center">
                    <p className="text-gray-600 mb-4">Report not found</p>
                    <button
                        onClick={() => navigate('/')}
                        className="text-brand-blue hover:underline"
                    >
                        Return to upload
                    </button>
                </div>
            </div>
        )
    }

    const similarityPercent = report.overall_similarity_percent || 0

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Header */}
            <header className="bg-white shadow-sm sticky top-0 z-10">
                <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-4">
                            <button
                                onClick={() => navigate('/')}
                                className="text-gray-600 hover:text-gray-900"
                            >
                                <ArrowLeft className="h-6 w-6" />
                            </button>
                            <div className="flex items-center space-x-3">
                                <FileText className="h-7 w-7 text-brand-blue" />
                                <div>
                                    <h1 className="text-xl font-bold text-gray-900">Plagiarism Report</h1>
                                    <p className="text-sm text-gray-500">{report.document_info?.filename}</p>
                                </div>
                            </div>
                        </div>

                        <div className="flex items-center space-x-3">
                            <button
                                onClick={() => handleDownload('json')}
                                disabled={downloadingFormat !== null}
                                className="px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 flex items-center space-x-2"
                            >
                                {downloadingFormat === 'json' ? (
                                    <Loader2 className="h-4 w-4 animate-spin" />
                                ) : (
                                    <Download className="h-4 w-4" />
                                )}
                                <span>JSON</span>
                            </button>
                            <button
                                onClick={() => handleDownload('pdf')}
                                disabled={downloadingFormat !== null}
                                className="px-4 py-2 bg-brand-blue text-white rounded-lg text-sm font-medium hover:bg-blue-600 disabled:opacity-50 flex items-center space-x-2"
                            >
                                {downloadingFormat === 'pdf' ? (
                                    <Loader2 className="h-4 w-4 animate-spin" />
                                ) : (
                                    <Download className="h-4 w-4" />
                                )}
                                <span>PDF Report</span>
                            </button>
                        </div>
                    </div>
                </div>
            </header>

            <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
                {/* 1. Overall Similarity Score */}
                <div className="bg-white rounded-2xl shadow-lg p-8 mb-8">
                    <div className="flex items-start justify-between">
                        <div>
                            <h2 className="text-2xl font-bold text-gray-900 mb-2">Overall Similarity</h2>
                            <p className="text-gray-600">
                                Total matched content
                            </p>
                        </div>

                        <div className={`text-center p-6 rounded-xl ${getSimilarityBgColor(similarityPercent)}`}>
                            <div className={`text-5xl font-bold ${getSimilarityColor(similarityPercent)}`}>
                                {similarityPercent.toFixed(1)}%
                            </div>
                            <div className="text-sm text-gray-600 mt-1">Plagiarized Content</div>
                        </div>
                    </div>
                </div>

                {/* 2. Detected Sources List (Reordered as requested) */}
                <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
                    <h3 className="text-xl font-semibold text-gray-900 mb-4 border-b pb-2">
                        Detected Sources
                    </h3>
                    {report.matches && report.matches.length > 0 ? (
                        <div className="space-y-3 max-h-96 overflow-y-auto">
                            {report.matches.map((match) => (
                                <div
                                    key={match.id}
                                    className="p-4 border border-gray-200 rounded-lg hover:border-red-500 cursor-pointer transition-all hover:bg-red-50"
                                    onClick={() => setSelectedMatch(match)}
                                >
                                    <div className="flex justify-between items-start mb-2">
                                        <div className="font-medium text-blue-700 hover:underline">
                                            <a href={match.source_url} target="_blank" rel="noopener noreferrer" onClick={(e) => e.stopPropagation()}>
                                                {match.source_title || match.source_url}
                                            </a>
                                        </div>
                                        <div className="text-sm font-bold text-red-600 bg-red-100 px-2 py-1 rounded">
                                            {(match.span_score * 100).toFixed(1)}%
                                        </div>
                                    </div>
                                    <div className="text-xs text-gray-500 truncate mb-2">{match.source_url}</div>
                                    <div className="text-sm text-gray-800 italic bg-white p-2 border rounded border-gray-100">
                                        "{match.source_snippet?.slice(0, 150)}..."
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div className="text-center py-8 text-gray-500">
                            No sources detected.
                        </div>
                    )}
                </div>

                {/* 3. Document Content with Red Highlights (New Section) */}
                <div className="bg-white rounded-lg shadow-lg p-8">
                    <h3 className="text-xl font-semibold text-gray-900 mb-6 border-b pb-2 flex items-center">
                        <FileText className="w-5 h-5 mr-2" />
                        Original Document Content
                    </h3>

                    <div className="prose max-w-none font-serif text-lg leading-relaxed text-gray-800">
                        {report.per_paragraph && report.per_paragraph.length > 0 ? (
                            report.per_paragraph.map((p) => (
                                <p key={p.index} className="mb-4 text-justify">
                                    {renderHighlightedParagraph(p)}
                                </p>
                            ))
                        ) : (
                            <div className="text-gray-500 italic">Document text content not available for display.</div>
                        )}
                    </div>
                </div>
            </main>
        </div>
    )
}
