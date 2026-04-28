import api from './api';

export const askChatbot = async (query) => {
  try {
    const response = await api.post('/chatbot/ask', { query });
    return response.data;
  } catch (err) {
    console.error('Chatbot API Error:', err);
    throw err;
  }
};


export const getTipOfTheDay = async () => {
  try {
    const response = await api.get('/chatbot/tip-of-the-day');
    return response.data;
  } catch (error) {
    console.error('Chatbot daily tip Error:', error);
    return { tip: 'Always check links before clicking!' };
  }
};


export default {
  askChatbot,
  getTipOfTheDay,
};
