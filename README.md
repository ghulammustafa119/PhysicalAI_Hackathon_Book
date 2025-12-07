# AI-Native Robotics & Humanoid Intelligence: An Interactive Book

This project is a submission for the Physical AI Hackathon. It is an interactive digital book that leverages a RAG-based AI chatbot to provide a dynamic and personalized learning experience.

## Project Vision

The goal is to transform traditional, passive reading into an active dialogue. Readers can not only study comprehensive chapters on AI-native robotics but also interact with an intelligent chatbot to get instant, context-aware explanations of complex topics. This creates a powerful, personalized learning environment that adapts to the user's level of understanding.

## Architecture

The project is a modern web application with a decoupled frontend and backend:

*   **Frontend:** A [Docusaurus](https://docusaurus.io/) site that serves the book's content. It is built with React, providing a fast, modern, and extensible user interface. The frontend includes a custom chatbot component for user interaction.
*   **Backend:** A [FastAPI](https://fastapi.tiangolo.com/) server that exposes a RAG (Retrieval-Augmented Generation) API. The backend is designed to:
    1.  Ingest the book's content into a vector database (Qdrant).
    2.  Receive user queries from the frontend.
    3.  Retrieve relevant passages from the vector database.
    4.  Use a Large Language Model (LLM) to generate a coherent and contextually accurate answer.
*   **Database:** [Qdrant](https://qdrant.tech/) is used as the vector store for efficient similarity search on the book's content embeddings.

## Current Status (Hackathon Submission)

This repository contains a minimal, viable demonstration of the project's vision. Given the time constraints of the hackathon, the focus has been on building the complete frontend user experience and mocking the backend interaction.

*   **✅ Implemented:**
    *   **Docusaurus Site:** The book's structure is in place with placeholder chapters.
    *   **UI/UX:** A clean, professional Docusaurus site is running.
    *   **Placeholder Content:** The book contains five sample chapters with placeholder text to simulate a complete book.
    *   **Chatbot UI:** A fully functional frontend chatbot component is integrated into the site.

*   **🚧 Placeholders & Mock-ups:**
    *   **Backend API:** The RAG backend is **not** implemented. The chatbot interaction is a **placeholder**.
    *   **Chatbot Responses:** The chatbot returns a hardcoded, delayed response to simulate an API call and demonstrate the intended user experience.
    *   **Personalization & Translation:** These features are part of the future vision and are not implemented.

## Getting Started

To run this project locally:

1.  **Navigate to the frontend directory:**
    ```bash
    cd frontend
    ```
2.  **Install dependencies:**
    ```bash
    npm install
    ```
3.  **Start the development server:**
    ```bash
    npm start
    ```
This will open the Docusaurus site in your browser at `http://localhost:3000`.

## Next Steps

With a solid foundation in place, the immediate next steps are:
1. Implement the FastAPI backend and the RAG pipeline.
2. Connect the frontend chatbot to the live backend API.
3. Ingest the full book content into the Qdrant vector database.
4. Develop the planned personalization and translation features.
