# 🛡️ LinkGuard AI - Phishing & Malicious Link Detection System

## 📝 Project Overview
**LinkGuard AI** is a state-of-the-art security platform designed to detect phishing and malicious URLs using a **Hybrid AI Architecture**. By combining classical machine learning ensembles with Large Language Models (LLMs), LinkGuard AI provides a robust, multi-layered defense mechanism against evolving cyber threats.

Developed as a final-year engineering project, this platform empowers users to verify link safety through real-time behavioral analysis, heuristic pattern matching, and contextual AI reasoning.

---

## 🌐 Live Demo
- **Frontend**: [https://linkguardai.vercel.app/](https://linkguardai.vercel.app/)
- **Backend API**: [https://linkguard-ai.onrender.com](https://linkguard-ai.onrender.com)


---

## 🧠 The Intelligence Behind LinkGuard AI

### 1. Hybrid AI Orchestration
LinkGuard AI utilizes a sophisticated three-tier analysis engine:
- **Tier 1: Lexical Feature Extraction**: A custom `URLExtractor` parses URLs to extract **44 unique behavioral features**, including Shannon entropy, brand hijacking markers, TLD risk scores, and subdomain depth.
- **Tier 2: ML Ensemble Classifiers**: Features are processed by **Random Forest** and **Decision Tree** models, providing a probabilistic verdict across three categories: *Benign*, *Social Engineering*, and *Malware*.
- **Tier 3: Contextual Reasoning (LLM)**: Integrates **Google Gemini Pro** for deep semantic analysis, explaining the "why" behind a threat and providing actionable safety advice.

### 2. Heuristic Defense Engine
Beyond machine learning, the system employs advanced rule-based logic:
- **Typosquatting Detection**: Uses the `SequenceMatcher` algorithm to identify visually similar domains targeting popular brands (e.g., `g00gle.com` vs `google.com`).
- **Path-Based Analysis**: Specifically targets phishing kits by identifying common patterns in login paths and credential harvesting indicators.
- **Smart Whitelisting**: High-authority domains and known safe services are cross-referenced to minimize false positives.

---

## ✨ Key Features
- **🔍 Real-time Deep Scanning**: Instant analysis of URLs for malicious patterns with millisecond latency.
- **🤖 Dual-Model Classification**: Robust prediction using Random Forest & Decision Tree ensembles.
- **💬 AI Security Assistant**: A dedicated chatbot powered by Gemini with automated model failover for 100% availability.
- **📜 Automated Security Tips**: A "Tip of the Day" system providing daily cybersecurity best practices.
- **📊 Modern Glassmorphic UI**: A premium, responsive dashboard built with React 19 and Tailwind CSS 4.0.

---

## 🛠️ Technology Stack

### **Backend (Python 3.10+)**
- **Core**: FastAPI (Asynchronous Framework)
- **AI/ML**: Scikit-Learn, Joblib, NumPy
- **Analysis**: TLDextract, SequenceMatcher (Heuristics)
- **Database**: PostgreSQL (Neon) with **Asynchronous SQLAlchemy**
- **Pattern**: Repository Pattern for decoupled data access

### **Frontend (React 19)**
- **Framework**: Vite + React 19 (Concurrent Mode & Suspense)
- **Styling**: Tailwind CSS 4.0 (Custom JIT Design System)
- **Icons**: Lucide React (Tree-shaken SVG icons)
- **Data Viz**: Recharts (Dynamic threat probability visualization)
- **State Management**: React Hooks (Custom logic encapsulation)
- **API Client**: Axios (with centralized interceptors and error handling)
- **Notifications**: React Hot Toast (Context-aware alerts)

---

## 🎨 Frontend Architecture & UI/UX

LinkGuard AI features a high-performance, accessible, and visually stunning user interface designed for both desktop and mobile environments.

### 1. Glassmorphic Design System
The UI utilizes a modern **Glassmorphism** aesthetic, characterized by:
- **Translucent Overlays**: White and dark-mode compatible surfaces with backdrop blur effects.
- **Dynamic Glows**: Indigo and blue accent glows that follow user focus and interaction.
- **Harmonious Palettes**: A carefully curated color system using Tailwind 4's expanded color primitives.

### 2. Core Frontend Components
- **`URLScanner`**: A specialized input component with real-time protocol validation and keyboard-first accessibility.
- **`ScanResult`**: A dynamic feedback engine that visualizes ML verdicts using semantic color-coding (Benign/Malicious) and confidence scoring.
- **`ChatAssistant`**: A persistent, AI-powered sidebar that provides real-time security consultations and daily cybersecurity tips.
- **`ErrorBoundary`**: A robust fallback system ensuring the UI remains functional even during unexpected API failures.

### 3. Logic & Performance
- **Custom Hooks Pattern**: Business logic is decoupled from UI components via hooks like `useURLScanner`, improving testability and reusability.
- **Asynchronous Data Flow**: Integrated with FastAPI endpoints using an optimized Axios service layer.
- **Lazy Loading**: Route-based code splitting and component lazy loading (React.lazy) ensure sub-second initial paint times.


### **AI Models**
- **Classifiers**: Random Forest & Decision Tree Ensembles
- **Generative AI**: Google Gemini Pro (Flash/Lite)

---

## 🏗️ Project Architecture
```mermaid
graph TD
    User((User)) -->|Submits URL| Frontend[React Dashboard]
    Frontend -->|API Request| Backend[FastAPI Server]
    
    subgraph "Analysis Engine"
        Backend -->|Extracts 44 Features| Extractor[URLExtractor]
        Extractor -->|Feature Vector| ML[ML Ensemble: RF/DT]
        Backend -->|Heuristic Check| Rules[Brand/TLD Rules]
        Backend -->|Contextual Analysis| Gemini[Google Gemini API]
    end
    
    ML -->|Verdict| Aggregator[Verdict Aggregator]
    Rules -->|Verdict| Aggregator
    Gemini -->|Explanation| Aggregator
    
    Aggregator -->|Result| DB[(Neon PostgreSQL)]
    Aggregator -->|Real-time Response| Frontend
```

---

## 🚀 API Endpoints (v1)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/url/analyze` | Full analysis of a URL (ML + Heuristics) |
| `POST` | `/api/v1/chatbot/ask` | Interact with the AI Security Assistant |
| `GET` | `/api/v1/chatbot/tip-of-the-day` | Fetch the daily security tip |
| `GET` | `/api/v1/healthcheck` | System status and DB connectivity check |

---

## 📂 Project Structure
```text
linkguard-ai/
├── backend/                # FastAPI Application
│   ├── app/
│   │   ├── api/v1/         # Endpoint definitions
│   │   ├── services/       # ML & Chat Logic (Lexical, URL, Chat)
│   │   ├── repositories/   # Data Access Layer
│   │   ├── ml_models/      # Pre-trained .joblib models
│   │   └── models/         # Database Schemas
│   ├── requirements.txt
│   └── .env
├── frontend/               # React Application (Vite-powered)
│   ├── src/
│   │   ├── components/     # Reusable UI (Scanner, Chat, Result, etc.)
│   │   ├── hooks/          # Custom hooks (useURLScanner)
│   │   ├── services/       # API abstraction layer (Axios)
│   │   ├── pages/          # Main application views (Dashboard/Home)
│   │   └── context/        # Global state management
│   ├── public/             # Static assets (logos, icons)
│   ├── tailwind.config.js  # Styling configuration
│   └── vite.config.js      # Build & dev server settings
└── README.md               # Project Documentation
```

---

## 🎯 Conclusion
LinkGuard AI represents a significant step forward in democratizing cybersecurity. By synthesizing classical ML's speed with Generative AI's reasoning, it provides a comprehensive tool that is both highly accurate and user-friendly.

