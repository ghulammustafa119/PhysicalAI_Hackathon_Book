const API_BASE_URL = 'http://localhost:8000/rag'; // Replace with your backend URL

export const sendChatbotQuery = async (query) => {
  try {
    const response = await fetch(`${API_BASE_URL}/query`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ text: query }),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data.response;
  } catch (error) {
    console.error("Error sending chatbot query:", error);
    return "Error: Unable to get response from chatbot backend.";
  }
};
