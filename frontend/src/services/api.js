import axios from 'axios';
import config from '../config';

const api = axios.create({
  baseURL: config.apiUrl,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const scanUrlAPI = async (url) => {
  const response = await api.post('/url/analyze', { url });
  return response.data;
};

export default api;