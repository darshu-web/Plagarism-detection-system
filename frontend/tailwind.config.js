/** @type {import('tailwindcss').Config} */
export default {
    content: [
        ".index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                // Similarity score gradient colors
                'similarity-low': '#10b981',     // Green
                'similarity-medium': '#f59e0b',   // Orange
                'similarity-high': '#ef4444',     // Red

                // Brand colors
                'brand-blue': '#3b82f6',
                'brand-dark': '#1e293b',
            },
            animation: {
                'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
            }
        },
    },
    plugins: [],
}
