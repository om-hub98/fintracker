import { apiClient } from './api';
import { AssistantChatRequest, AssistantChatResponse } from '../types/assistant';

export const assistantApi = {
  chat: async (payload: AssistantChatRequest): Promise<AssistantChatResponse> => {
    const response = await apiClient.post<AssistantChatResponse>('/assistant/chat', payload);
    return response.data;
  },
};

