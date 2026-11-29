import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
// In local development, forward /api requests to the Python backend (uvicorn on port 8000).
export default defineConfig({ plugins: [react()], server: { proxy: { "/api": "http://localhost:8000" } } });
