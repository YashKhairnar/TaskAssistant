# SprintSage Frontend

A modern Next.js frontend application for displaying tasks from the SprintSage backend.

## Features

- 📋 Display all tasks from the database
- 🎨 Beautiful UI with Tailwind CSS
- 📱 Responsive design
- 🔄 Real-time task fetching
- 🏷️ Priority and status badges
- 📅 Due date and estimate display

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- Backend API running on `http://localhost:8000`

### Installation

1. Install dependencies:
```bash
npm install
```

2. Set environment variables (optional):
```bash
# Create .env.local file
NEXT_PUBLIC_API_URL=http://localhost:8000
```

3. Run the development server:
```bash
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend/
├── app/
│   ├── layout.tsx      # Root layout
│   ├── page.tsx        # Home page
│   └── globals.css     # Global styles
├── components/
│   └── TaskCard.tsx    # Task card component
├── lib/
│   └── api.ts          # API client and utilities
└── package.json
```

## Building for Production

```bash
npm run build
npm start
```

## API Integration

The frontend connects to the FastAPI backend at `http://localhost:8000/tasks` to fetch all tasks. Make sure your backend is running before starting the frontend.

