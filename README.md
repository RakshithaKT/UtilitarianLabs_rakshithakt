# MLA Insights Dashboard

Welcome to the **MLA Insights Dashboard** repository. This project is a comprehensive data visualization and analytics platform built to track engagement, benchmark competitor performance, analyze public sentiment, and provide actionable outreach recommendations for political candidates.

## 🚀 Features

- **Executive Summary:** High-level metrics tracking total followers, posts, likes, and comments.
- **Competitor Benchmarking:** Dynamic Recharts graphs that compare volume and impact against key competitors.
- **Content Strategy & Topic Distribution:** NLP-driven domain categorization to identify which topics resonate most.
- **Public Sentiment Analysis:** Sentiment distribution (Positive/Neutral/Negative) powered by HuggingFace ML models based on public comments.
- **Outreach Recommendations:** Data-driven, actionable insights tailored to improve the candidate's outreach and digital strategy.
- **Modern UI/UX:** A standardized, clean, and welcoming interface built with Tailwind CSS, featuring subtle animations and crisp typography.

## 🛠️ Tech Stack

- **Frontend:** React (v19), Vite, Tailwind CSS, Recharts, Lucide React
- **Backend/Data Scripts:** Python (Data pipeline, Scraping, Sentiment Analysis)

## 📁 Repository Structure

```text
├── backend/
│   └── scripts/       # Python scripts for scraping and data processing
├── data/              # JSON data dumps and raw inputs (Ignored in Git)
├── frontend/          # React + Vite application
│   ├── public/        # Static assets and images
│   └── src/           # React components, styles, and logic
```

## 💻 Getting Started (For Developers & Testers)

### Prerequisites
- Node.js (v18 or higher)
- npm or yarn

### Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/RakshithaKT/UtilitarianLabs_rakshithakt.git
   cd UtilitarianLabs_rakshithakt/frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Run the development server**
   ```bash
   npm run dev
   ```

4. **View the application**
   Open your browser and navigate to `http://localhost:5173` to see the live dashboard.

## 🚀 Deployment

This project is configured and optimized to be deployed instantly on platforms like **Vercel** or **Netlify**.
- Simply connect this GitHub repository to your Vercel/Netlify dashboard.
- Ensure the Build Command is set to `npm run build` and the Output Directory is `dist`.
