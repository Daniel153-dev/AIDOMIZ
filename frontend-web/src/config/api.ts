export const API_BASE_URL = 'http://192.168.1.101:8000';

export const API_ENDPOINTS = {
  register: `${API_BASE_URL}/api/v1/auth/register/`,
  login: `${API_BASE_URL}/api/v1/auth/login/`,
  logout: `${API_BASE_URL}/api/v1/auth/logout/`,
  profile: `${API_BASE_URL}/api/v1/auth/profile/`,
  providersByCategory: `${API_BASE_URL}/api/v1/auth/prestataires/by-category/`,
  conversations: `${API_BASE_URL}/api/v1/auth/conversations/`,
  conversationWithUser: (userId: number) => `${API_BASE_URL}/api/v1/auth/conversations/with-user/${userId}/`,
  sendMessage: `${API_BASE_URL}/api/v1/auth/messages/`,
  updateOnlineStatus: `${API_BASE_URL}/api/v1/auth/status/online/`,
  getUserStatus: (userId: number) => `${API_BASE_URL}/api/v1/auth/status/user/${userId}/`,
  setTypingStatus: `${API_BASE_URL}/api/v1/auth/status/typing/`,
  getTypingStatus: (conversationId: number) => `${API_BASE_URL}/api/v1/auth/status/typing/${conversationId}/`,
};

