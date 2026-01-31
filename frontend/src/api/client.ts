import axios from 'axios'

const API_BASE_URL = '/api'

export interface UploadResponse {
    job_id: string
    document_id: string
    status: string
    message: string
}

export interface JobStatus {
    job_id: string
    status: string
    progress_percent: number
    current_step: string | null
    error_message: string | null
    created_at: string
    updated_at: string
    completed_at: string | null
}

export interface Match {
    id: number
    span_start: number
    span_end: number
    matched_text: string
    source_url: string
    source_title: string | null
    source_type: 'internet' | 'publication' | 'student_paper'
    source_snippet: string | null
    lexical_score: number
    semantic_score: number
    paraphrase_score: number
    citation_match_flag: number
    span_score: number
    match_type: 'exact' | 'paraphrase' | 'semantic'
}

export interface ReportData {
    job_id: string
    document_id: string
    status: string
    analysis_complete: boolean
    document_info?: {
        filename: string
        file_type: string
        char_count: number
        word_count: number
        metadata: any
    }
    overall_similarity_percent: number
    top_sources: any[]
    matches: Match[]
    per_paragraph: Array<{
        index: number
        text: string
        char_start: number
        char_end: number
        similarity_percent: number
    }>
    created_at?: string
    completed_at?: string
    progress_percent?: number
    current_step?: string
    error_message?: string
}

// API client
class ApiClient {
    async uploadFile(file: File): Promise<UploadResponse> {
        const formData = new FormData()
        formData.append('file', file)

        const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        })

        return response.data
    }

    async uploadUrl(url: string): Promise<UploadResponse> {
        const formData = new FormData()
        formData.append('url', url)

        const response = await axios.post(`${API_BASE_URL}/upload`, formData)
        return response.data
    }

    async startAnalysis(jobId: string, options?: any): Promise<any> {
        const response = await axios.post(`${API_BASE_URL}/analyze`, {
            job_id: jobId,
            options: options || {}
        })

        return response.data
    }

    async getJobStatus(jobId: string): Promise<JobStatus> {
        const response = await axios.get(`${API_BASE_URL}/upload/${jobId}`)
        return response.data
    }

    async getReport(jobId: string): Promise<ReportData> {
        const response = await axios.get(`${API_BASE_URL}/report/${jobId}`)
        return response.data
    }

    async downloadReport(jobId: string, format: 'pdf' | 'zip' | 'json'): Promise<Blob> {
        const response = await axios.get(`${API_BASE_URL}/download/${jobId}`, {
            params: { format },
            responseType: 'blob'
        })

        return response.data
    }
}

export const apiClient = new ApiClient()
