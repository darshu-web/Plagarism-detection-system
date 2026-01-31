import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import UploadPage from './pages/UploadPage'
import AnalysisPage from './pages/AnalysisPage'
import ResultsPage from './pages/ResultsPage'

function App() {
    return (
        <BrowserRouter>
            <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
                <Routes>
                    <Route path="/" element={<UploadPage />} />
                    <Route path="/analyze/:jobId" element={<AnalysisPage />} />
                    <Route path="/results/:jobId" element={<ResultsPage />} />
                    <Route path="*" element={<Navigate to="/" replace />} />
                </Routes>
            </div>
        </BrowserRouter>
    )
}

export default App
